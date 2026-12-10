#!/usr/bin/env node
'use strict';

const fs = require('node:fs');
const fsp = require('node:fs/promises');
const path = require('node:path');
const os = require('node:os');
const crypto = require('node:crypto');
const { spawn, spawnSync } = require('node:child_process');
const { Readable, Transform } = require('node:stream');
const { pipeline } = require('node:stream/promises');

const maxPackage = 200 * 1024 * 1024;
const compatibleProtocol = 1;
const root = process.env.BRANDCHECK_COLLECTOR_HOME || (process.platform === 'darwin'
  ? path.join(os.homedir(), 'Library', 'Application Support', 'BrandCheckerCollector')
  : path.join(process.env.LOCALAPPDATA || path.join(os.homedir(), '.local', 'share'), 'BrandCheckerCollector'));
const versions = path.join(root, 'versions');
const currentFile = path.join(root, 'current.json');
const feedFile = path.join(root, 'latest.json');
function resolveTarget() {
  if (process.platform === 'win32') {
    return process.arch === 'x64' ? 'windows-x64' : undefined;
  }
  if (process.platform === 'darwin') {
    if (process.arch === 'arm64') return 'macos-arm64';
    if (process.arch === 'x64') {
      // Handle Rosetta 2 hosts where Node/WorkBuddy runs as x64 on Apple Silicon.
      const sysctl = spawnSync('/usr/sbin/sysctl', ['-n', 'hw.optional.arm64'], {
        encoding: 'utf8', timeout: 1500, windowsHide: true,
      });
      if (sysctl.status === 0 && sysctl.stdout.trim() === '1') return 'macos-arm64';
      return 'macos-x64';
    }
  }
  return undefined;
}
const target = resolveTarget();
const executable = process.platform === 'win32' ? 'brandchecker-collector.exe' : 'brandchecker-collector';
const windowsRuntime = 'windows-python-embed';
const tar = process.platform === 'win32'
  ? path.join(process.env.SystemRoot || 'C:\\Windows', 'System32', 'tar.exe') : '/usr/bin/tar';
const taskIdPattern = /^collector_[a-f0-9]{32}$/;
let trust;

class LaunchError extends Error {
  constructor(code, message, fields = {}) {
    super(message);
    this.result = { ok: false, code, error: message, ...fields };
  }
}

function readJson(file) {
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (error) {
    if (error.code === 'ENOENT') return null;
    throw error;
  }
}

function writeJson(file, value) {
  fs.mkdirSync(path.dirname(file), { recursive: true, mode: 0o700 });
  const temp = file + '.' + crypto.randomUUID() + '.tmp';
  try {
    fs.writeFileSync(temp, JSON.stringify(value), { flag: 'wx', mode: 0o600 });
    fs.renameSync(temp, file);
  } catch (error) {
    try { fs.rmSync(temp, { force: true }); } catch { /* Keep the original write error. */ }
    throw error;
  }
}

function isBuild(value) {
  return Number.isSafeInteger(value) && value >= 1 && value <= 999999999999;
}

function allowedURL(value, origins) {
  const url = new URL(value);
  const local = ['127.0.0.1', '[::1]', 'localhost'].includes(url.hostname);
  if (url.username || url.password || url.hash || !origins.includes(url.origin)
    || !(url.protocol === 'https:' || (url.protocol === 'http:' && trust.test_loopback === true && local))) {
    throw new LaunchError('BAD_RELEASE_URL', '采集器分发地址未获信任');
  }
  return url;
}

function verify(envelope) {
  if (!envelope || typeof envelope.key_id !== 'string' || typeof envelope.payload !== 'string'
    || typeof envelope.signature !== 'string' || envelope.payload.length > 96000
    || !Object.hasOwn(trust.public_keys, envelope.key_id)) {
    throw new LaunchError('UNTRUSTED_MANIFEST', '采集器清单的签名身份无效');
  }
  const bytes = Buffer.from(envelope.payload, 'base64url');
  const signature = Buffer.from(envelope.signature, 'base64url');
  if (signature.length !== 64 || !crypto.verify(null, bytes, trust.public_keys[envelope.key_id], signature)) {
    throw new LaunchError('UNTRUSTED_MANIFEST', '采集器清单验签失败');
  }
  const data = JSON.parse(bytes.toString('utf8'));
  const pkg = data.package;
  if (data.schema !== 1 || data.product !== 'brandchecker-collector' || data.target !== target
    || !isBuild(data.build) || !isBuild(data.min_supported_build) || data.min_supported_build > data.build
    || !Number.isSafeInteger(data.protocol) || data.protocol < 1
    || typeof data.version !== 'string' || !/^\d+\.\d+\.\d+(?:[-+][a-zA-Z0-9.-]+)?$/.test(data.version)
    || !/^[a-f0-9]{40}$/.test(data.engine_commit)
    || (data.main_version !== undefined && (typeof data.main_version !== 'string'
      || !/^v\d+\.\d+\.\d+$/.test(data.main_version)))
    || !Array.isArray(data.notes) || data.notes.some(note => typeof note !== 'string' || note.length > 500)
    || data.notes.length > 25 || !pkg
    || ![pkg.size, pkg.executable_size].every(n => Number.isSafeInteger(n) && n > 0 && n <= maxPackage)
    || ![pkg.sha256, pkg.executable_sha256].every(s => typeof s === 'string' && /^[a-f0-9]{64}$/.test(s))
    || (pkg.format !== undefined && (target !== 'windows-x64' || pkg.format !== windowsRuntime
      || typeof pkg.runtime_sha256 !== 'string' || !/^[a-f0-9]{64}$/.test(pkg.runtime_sha256)))) {
    throw new LaunchError('BAD_MANIFEST', '采集器清单不匹配本机目标或格式无效');
  }
  allowedURL(pkg.url, trust.download_origins);
  return data;
}

async function digest(file, size) {
  const info = await fsp.lstat(file);
  if (!info.isFile() || info.size !== size) {
    throw new LaunchError('BAD_PACKAGE', '采集器文件大小或类型不符');
  }
  const hash = crypto.createHash('sha256');
  for await (const chunk of fs.createReadStream(file)) hash.update(chunk);
  return hash.digest('hex');
}

function runtimePath(name) {
  return name.startsWith('runtime/') && name.split('/').every(part => /^[A-Za-z0-9_.+-]+$/.test(part)
    && !part.endsWith('.') && !/^(?:con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\.|$)/i.test(part));
}

async function runtimeDigest(dir) {
  const files = [];
  async function readDirectory(relative) {
    const folder = path.join(dir, relative);
    if (!(await fsp.lstat(folder)).isDirectory()) throw new LaunchError('BAD_PACKAGE', 'Windows 运行时目录无效');
    for (const entry of await fsp.readdir(folder, { withFileTypes: true })) {
      const name = `${relative}/${entry.name}`;
      if (!runtimePath(name)) throw new LaunchError('BAD_PACKAGE', 'Windows 运行时路径无效');
      if (entry.isDirectory()) await readDirectory(name);
      else if (entry.isFile()) files.push(name);
      else throw new LaunchError('BAD_PACKAGE', 'Windows 运行时文件类型无效');
    }
  }
  await readDirectory('runtime');
  const hash = crypto.createHash('sha256');
  let size = 0;
  for (const name of files.sort()) {
    const file = path.join(dir, name);
    const info = await fsp.lstat(file);
    size += info.size;
    if (size > maxPackage) throw new LaunchError('BAD_PACKAGE', 'Windows 运行时超过包大小限制');
    hash.update(`${await digest(file, info.size)} ${info.size} ${name}\n`);
  }
  return hash.digest('hex');
}

async function verifiedBinary(dir, pkg) {
  const embedded = pkg.format === windowsRuntime;
  const binary = path.join(dir, embedded ? 'runtime/python.exe' : executable);
  if (await digest(binary, pkg.executable_size) !== pkg.executable_sha256
    || (embedded && await runtimeDigest(dir) !== pkg.runtime_sha256)) {
    throw new LaunchError('BAD_PACKAGE', '采集器运行文件与清单不符');
  }
  return binary;
}

async function installed(pointer = readJson(currentFile)) {
  if (!pointer) return null;
  if (!isBuild(pointer.build)) throw new LaunchError('BAD_LOCAL_INSTALL', '本机采集器版本记录无效');
  const dir = path.join(versions, String(pointer.build));
  if (!fs.lstatSync(dir).isDirectory()) throw new LaunchError('BAD_LOCAL_INSTALL', '本机采集器目录无效');
  const data = verify(readJson(path.join(dir, 'manifest.json')));
  if (data.build !== pointer.build || data.protocol !== compatibleProtocol) {
    throw new LaunchError('BAD_LOCAL_INSTALL', '本机采集器验真失败，请重新安装官方采集器');
  }
  return { binary: await verifiedBinary(dir, data.package), data };
}

async function fetchFeed() {
  const base = new URL(trust.manifest_base);
  const url = allowedURL(base.href.replace(/\/+$/, '') + '/' + target + '.json', [base.origin]);
  let response;
  try {
    response = await fetch(url, { redirect: 'error', signal: AbortSignal.timeout(8000) });
  } catch (error) {
    throw new LaunchError('FEED_UNAVAILABLE', '无法读取采集器版本清单', {
      detail: error?.name === 'TimeoutError' ? '请求版本清单超时' : (error?.message || String(error)),
    });
  }
  if (!response.ok) {
    throw new LaunchError('FEED_UNAVAILABLE', '无法读取采集器版本清单', { http_status: response.status });
  }
  let text = '';
  for await (const chunk of response.body) {
    text += Buffer.from(chunk).toString('ascii');
    if (text.length > 100000) throw new LaunchError('BAD_MANIFEST', '采集器清单过大');
  }
  const envelope = JSON.parse(text);
  const data = verify(envelope);
  let cachedBuild = 0;
  let cached = null;
  try {
    cached = readJson(feedFile);
    if (cached) cachedBuild = verify(cached).build;
  } catch { /* A freshly verified feed repairs a corrupt cache. */ }
  if (data.build < cachedBuild) {
    throw new LaunchError('STALE_MANIFEST', '采集器清单版本低于已知版本');
  }
  if (cached?.payload !== envelope.payload || cached.signature !== envelope.signature || cached.key_id !== envelope.key_id) {
    writeJson(feedFile, envelope);
  }
  return { envelope, data };
}

async function feed() {
  try {
    return { ...await fetchFeed(), current: true };
  } catch (error) {
    const feedError = error instanceof LaunchError ? (error.result.detail || error.result.error) : (error?.message || String(error));
    try {
      const envelope = readJson(feedFile);
      return envelope ? { envelope, data: verify(envelope), current: false, feedError } : { feedError };
    } catch {
      return { feedError };
    }
  }
}

function releaseView(data) {
  return { version: data.version, build: data.build, notes: data.notes, size: data.package.size,
    main_version: data.main_version, engine_commit: data.engine_commit,
    download_origin: new URL(data.package.url).origin };
}

function updateNotice(local, release, showSkipped = false) {
  const skipped = readJson(path.join(root, 'skip.json'));
  if (!local || !release?.data || release.data.build <= local.data.build
    || release.data.protocol !== compatibleProtocol) return null;
  if (showSkipped || skipped?.build !== release.data.build) return releaseView(release.data);
  return null;
}

async function check(showSkipped = false) {
  let local = null;
  let invalid = false;
  try { local = await installed(); } catch { invalid = true; }
  const rawRelease = await feed();
  const release = rawRelease?.data ? rawRelease : null;
  const minimum = Math.max(local?.data.min_supported_build || 0, release?.data.min_supported_build || 0);
  const required = Boolean(local && local.data.build < minimum);
  const view = {
    ok: true,
    status: invalid ? 'invalid' : !local ? 'missing' : required ? 'update_required' : 'ready',
    installed: local ? releaseView(local.data) : null,
    latest: release ? releaseView(release.data) : null,
    version_check: release?.current ? 'verified' : 'unavailable',
    update: updateNotice(local, release, showSkipped),
  };
  if (rawRelease?.feedError) view.feed_error = rawRelease.feedError;
  if (view.update && !required) view.choices = ['now', 'after', 'skip'];
  return { local, release, view };
}

async function download(pkg, destination) {
  const url = allowedURL(pkg.url, trust.download_origins);
  const response = await fetch(url, { redirect: 'error', signal: AbortSignal.timeout(120000) });
  if (!response.ok || !response.body) throw new LaunchError('DOWNLOAD_FAILED', '无法下载官方采集器版本包');
  let size = 0;
  const limit = new Transform({
    transform(chunk, _, callback) {
      size += chunk.length;
      if (size > pkg.size) callback(new LaunchError('BAD_PACKAGE', '采集器包超过签名清单大小'));
      else callback(null, chunk);
    },
  });
  await pipeline(Readable.fromWeb(response.body), limit, fs.createWriteStream(destination, { flags: 'wx', mode: 0o600 }));
  if (await digest(destination, pkg.size) !== pkg.sha256) {
    throw new LaunchError('BAD_PACKAGE', '下载包的 SHA-256 不匹配');
  }
}

function extractExecutable(archive, binary) {
  const args = ['-tf', archive];
  const listing = spawnSync(tar, args, { encoding: 'utf8', timeout: 15000, windowsHide: true });
  if (listing.status !== 0 || listing.stdout.trim() !== executable) {
    throw new LaunchError('BAD_PACKAGE', '采集器 ZIP 内容不符合发布格式');
  }
  const fd = fs.openSync(binary, 'wx', 0o700);
  try {
    const result = spawnSync(tar, ['-xOf', archive, executable], {
      stdio: ['ignore', fd, 'pipe'], timeout: 30000, windowsHide: true,
    });
    if (result.status !== 0) throw new LaunchError('BAD_PACKAGE', '无法读取采集器可执行文件');
  } finally {
    fs.closeSync(fd);
  }
}

function extractRuntime(archive, stage) {
  const options = { encoding: 'utf8', timeout: 30000, windowsHide: true };
  const listing = spawnSync(tar, ['-tf', archive], options);
  const names = listing.status === 0 ? listing.stdout.trimEnd().split(/\r?\n/) : [];
  const unique = new Set(names.map(name => name.toLowerCase()));
  if (!unique.has('runtime/python.exe') || unique.size !== names.length || names.some(name => !runtimePath(name))) {
    throw new LaunchError('BAD_PACKAGE', '采集器 ZIP 内容不符合 Windows 运行时格式');
  }
  if (spawnSync(tar, ['-xf', archive, '-C', stage], options).status !== 0) {
    throw new LaunchError('BAD_PACKAGE', '无法解压 Windows 运行时');
  }
}

function staleOwnerDraft(dir, entry) {
  const name = entry.name;
  if (!entry.isFile() || !(name.startsWith('.write-') || (name.startsWith('owner.json.') && name.endsWith('.tmp')))) {
    return false;
  }
  try {
    const file = path.join(dir, name);
    const info = fs.lstatSync(file);
    if (!info.isFile() || info.size > 4096 || Date.now() - info.mtimeMs < 30000) return false;
    const owner = readJson(file);
    if (!owner?.nonce || !['collect', 'update'].includes(owner.kind)
      || !Number.isSafeInteger(owner.pid) || owner.pid <= 0) return false;
    process.kill(owner.pid, 0);
  } catch (error) {
    return error.code === 'ESRCH';
  }
  return false;
}

function getOperation(name = 'operation.lock') {
  const dir = path.join(root, name);
  const file = path.join(dir, 'owner.json');
  const busy = () => new LaunchError('BUSY', '有采集或升级操作在运行，请等到任务收尾后升级');
  fs.mkdirSync(root, { recursive: true, mode: 0o700 });
  try {
    fs.mkdirSync(dir, { mode: 0o700 });
  } catch (error) {
    if (error.code !== 'EEXIST') throw error;
    try {
      const previous = readJson(file);
      if (previous?.kind === 'update' && /^[a-f0-9-]{36}$/.test(previous.nonce) && !isAlive(previous.pid)) {
        // Keep this unique, nonempty tombstone so competing reclaimers cannot rename a new owner's lock.
        fs.renameSync(dir, path.join(root, '.abandoned-' + previous.nonce));
        fs.mkdirSync(dir, { mode: 0o700 });
      } else {
        const drafts = fs.readdirSync(dir, { withFileTypes: true });
        const reclaimable = drafts.length
          ? drafts.every(draft => staleOwnerDraft(dir, draft)) : Date.now() - fs.statSync(dir).mtimeMs >= 30000;
        if (!reclaimable) throw busy();
      }
    } catch (stateError) {
      if (stateError.code !== 'ENOENT') throw stateError;
      fs.mkdirSync(dir, { recursive: true, mode: 0o700 });
    }
  }
  const nonce = crypto.randomUUID();
  try {
    fs.writeFileSync(file, JSON.stringify({ kind: 'update', nonce, pid: process.pid }), { flag: 'wx', mode: 0o600 });
  } catch (error) {
    if (error.code === 'EEXIST' || error.code === 'ENOENT') throw busy();
    throw error;
  }
  return () => {
    if (readJson(file)?.nonce === nonce) {
      const finished = path.join(root, '.operation-' + nonce + '.finished');
      fs.renameSync(dir, finished);
      if (name !== 'operation.lock') {
        try { fs.rmSync(finished, { recursive: true }); } catch { /* Owner has already released the lock. */ }
      }
    }
  };
}

function call(binary, args, format) {
  const commandArgs = format === windowsRuntime ? ['-B', '-m', 'collector', ...args] : args;
  const timeout = args[0] === 'prepare' ? 180000 : 90000;
  const result = spawnSync(binary, commandArgs, { encoding: 'utf8', timeout, windowsHide: true,
    maxBuffer: 512 * 1024, stdio: ['ignore', 'pipe', 'pipe'] });
  try {
    const data = JSON.parse(result.stdout);
    if (typeof data.ok !== 'boolean' || (result.status !== 0 && data.ok)) throw new Error('bad response');
    return data;
  } catch {
    const fields = {};
    if (result.error?.code) fields.reason = result.error.code;
    if (result.signal) fields.signal = result.signal;
    if (Number.isInteger(result.status)) fields.exit_status = result.status;
    const stderr = typeof result.stderr === 'string' ? result.stderr.trim() : '';
    if (stderr) fields.detail = stderr.slice(-400);
    let message = '采集器命令未返回有效结果';
    if (result.error?.code === 'ENOEXEC') message = '采集器可执行文件与当前系统架构不兼容';
    else if (result.error?.code === 'ETIMEDOUT') message = '采集器命令执行超时';
    else if (process.platform === 'darwin' && result.signal === 'SIGKILL') {
      message = '采集器进程被系统安全策略终止，请检查系统拦截或重新安装官方采集器';
    }
    throw new LaunchError('COLLECTOR_EXECUTION_FAILED', message, fields);
  }
}

function isAlive(pid) {
  if (!Number.isSafeInteger(pid) || pid <= 0) return false;
  try { process.kill(pid, 0); return true; } catch (error) { return error.code !== 'ESRCH'; }
}

function preparedPath(data) {
  return path.join(versions, '.prepared-' + data.build + '-' + data.package.sha256);
}

function isSkipped(build) {
  return readJson(path.join(root, 'skip.json'))?.build === build;
}

const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
const terminal = new Set(['completed', 'partial', 'failed', 'cancelled', 'interrupted']);

async function prepareRelease(release) {
  const data = release.data;
  const prepared = preparedPath(data);
  const deadline = Date.now() + 150000;
  let unlock;
  while (!unlock) {
    if (fs.existsSync(prepared)) return prepared;
    try { unlock = getOperation('download-' + data.build + '.lock'); }
    catch (error) {
      if (error.result?.code !== 'BUSY' || Date.now() >= deadline) throw error;
      await delay(150);
    }
  }
  let stage;
  try {
    if (fs.existsSync(prepared)) return prepared;
    fs.mkdirSync(versions, { recursive: true, mode: 0o700 });
    stage = path.join(versions, '.downloading-' + data.build + '-' + data.package.sha256);
    // The build lock makes a leftover directory from a terminated worker safe to retry.
    if (fs.existsSync(stage)) fs.rmSync(stage, { recursive: true, force: true });
    fs.mkdirSync(stage, { mode: 0o700 });
    const archive = path.join(stage, 'package.zip');
    const pkg = data.package;
    await download(pkg, archive);
    if (pkg.format === windowsRuntime) extractRuntime(archive, stage);
    else extractExecutable(archive, path.join(stage, executable));
    const binary = await verifiedBinary(stage, pkg);
    const info = call(binary, ['version'], pkg.format);
    if (!info.ok || info.build !== data.build || info.version !== data.version
      || info.protocol !== compatibleProtocol || info.engine_commit !== data.engine_commit) {
      throw new LaunchError('BAD_PACKAGE', '采集器声明的版本、协议或引擎提交与清单不符');
    }
    writeJson(path.join(stage, 'manifest.json'), release.envelope);
    fs.renameSync(stage, prepared);
    stage = undefined;
    return prepared;
  } finally {
    try { if (stage) fs.rmSync(stage, { recursive: true, force: true }); }
    catch { /* Preserve the preparation error if the host protects the temporary directory. */ }
    finally { unlock(); }
  }
}

async function activate(release, automatic = false) {
  const data = release.data;
  const unlock = getOperation();
  try {
    const pointer = readJson(currentFile);
    if (pointer && pointer.build > data.build) throw new LaunchError('STALE_MANIFEST', '禁止降级采集器');
    if (automatic && isSkipped(data.build)) return { ok: true, status: 'skipped' };
    if (pointer?.build === data.build) {
      try {
        const local = await installed();
        return { ok: true, status: 'ready', installed: releaseView(local.data) };
      } catch { /* Repair a damaged installation only from verified files. */ }
    }
    const prepared = preparedPath(data);
    const destination = path.join(versions, String(data.build));
    // A process may have stopped after the directory rename but before publishing current.json.
    const candidate = fs.existsSync(prepared) ? prepared : destination;
    try {
      if (!fs.lstatSync(candidate).isDirectory()) throw new LaunchError('BAD_PACKAGE', '候选版本目录无效');
      const envelope = readJson(path.join(candidate, 'manifest.json'));
      if (verify(envelope).build !== data.build || envelope.payload !== release.envelope.payload) {
        throw new LaunchError('RELEASE_CHANGED', '候选版本与发布清单不一致');
      }
      await verifiedBinary(candidate, data.package);
    } catch (error) {
      // Discard only the staged copy. The next check can prepare a fresh one.
      if (candidate === prepared && fs.existsSync(prepared)) {
        fs.renameSync(prepared, path.join(versions, '.invalid-' + crypto.randomUUID()));
      }
      throw error;
    }
    if (automatic && isSkipped(data.build)) return { ok: true, status: 'skipped' };
    if (candidate !== destination) {
      if (fs.existsSync(destination)) fs.renameSync(destination, path.join(versions, '.previous-' + crypto.randomUUID()));
      fs.renameSync(prepared, destination);
    }
    writeJson(currentFile, { build: data.build, previous_build: pointer?.build || null });
    return { ok: true, status: 'ready', installed: releaseView(data) };
  } finally { unlock(); }
}

async function selectedRelease(build) {
  if (!isBuild(build)) throw new LaunchError('SELECT_VERSION', '请先检查版本并确认本次要安装的 build');
  const release = await fetchFeed();
  if (release.data.build !== build || release.data.protocol !== compatibleProtocol) {
    throw new LaunchError('RELEASE_CHANGED', '当前发布版本已变化，请重新核对更新日志');
  }
  return release;
}

async function install(build) {
  const release = await selectedRelease(build);
  const pointer = readJson(currentFile);
  if (pointer?.build === build) {
    try { return { ok: true, status: 'ready', installed: releaseView((await installed()).data) }; }
    catch { /* Rebuild the selected installation from its signed release. */ }
  }
  await prepareRelease(release);
  try { return await activate(await selectedRelease(build)); }
  catch (error) {
    if (error.result?.code === 'BUSY') {
      const taskId = readJson(path.join(root, 'operation.lock', 'owner.json'))?.task_id;
      if (taskIdPattern.test(taskId)) queueDownload(build, taskId);
    }
    throw error;
  }
}

function queueDownload(build, taskId) {
  try {
    const child = spawn(process.execPath, [__filename, '_deferred', String(build), ...(taskId ? [taskId] : [])],
      { detached: true, stdio: 'ignore', windowsHide: true });
    child.on('error', () => {}); // Another entry retries if the host terminates background work.
    child.unref();
  } catch { /* A background update must not change the result of a successful task. */ }
}

async function deferred(build, taskId) {
  if (taskId && !taskIdPattern.test(taskId)) throw new LaunchError('INVALID_TASK_ID', '采集任务 ID 无效');
  const release = await selectedRelease(build);
  if (isSkipped(build) || readJson(currentFile)?.build >= build) return { ok: true };
  if (!taskId) {
    const active = readJson(path.join(root, 'operation.lock', 'owner.json'));
    if (active?.kind === 'collect' && taskIdPattern.test(active.task_id)) taskId = active.task_id;
  }
  await prepareRelease(release);
  if (!taskId) return { ok: true };
  for (;;) {
    const owner = readJson(path.join(root, 'operation.lock', 'owner.json'));
    if (!owner || owner.task_id !== taskId || !isAlive(owner.pid)) break;
    await delay(500);
  }
  const local = await installed();
  if (local && local.data.build < build && !isSkipped(build)) {
    const result = call(local.binary, ['status', taskId], local.data.package.format);
    if (result.ok && terminal.has(result.status)) await activate(await selectedRelease(build), true);
  }
  return { ok: true };
}

async function checkOnEntry(showSkipped) {
  const checked = await check(showSkipped);
  const {release, view} = checked;
  if (!view.update || view.status !== 'ready' || !release?.current || isSkipped(view.update.build)) return view;
  const notice = path.join(root, 'update-notice.json');
  view.notify_update = showSkipped || readJson(notice)?.build !== view.update.build;
  if (view.notify_update) writeJson(notice, { build: view.update.build });
  if (!fs.existsSync(preparedPath(release.data))) {
    queueDownload(view.update.build);
    return view;
  }
  try {
    const applied = await activate(release, true);
    if (applied.installed) return { ...view, installed: applied.installed, update: null, notify_update: false, choices: [] };
  } catch (error) {
    if (error.result?.code !== 'BUSY') view.update_error = error.result?.code || 'UPDATE_FAILED';
  }
  return view;
}

async function start(taskId, browser, choice = 'after', expectedBuild) {
  if (!taskIdPattern.test(taskId) || !['now', 'after', 'skip'].includes(choice)
    || (browser && !['chrome', 'edge'].includes(browser))) {
    throw new LaunchError('INVALID_START', '采集任务或升级选项无效');
  }
  let { local, release, view } = await check();
  if (choice === 'now') {
    try {
      await install(expectedBuild);
    } catch (error) {
      const result = error instanceof LaunchError ? error.result : { ok: false, code: 'UPDATE_FAILED', error: '升级未完成' };
      return { ...result, continue_current: result.code !== 'BUSY' && view.status === 'ready', installed: view.installed };
    }
    ({ local, release, view } = await check());
  }
  if (view.status !== 'ready' || !local) {
    throw new LaunchError('INSTALL_REQUIRED', '请先安装受支持的采集器', { release: view });
  }
  if (choice === 'skip' && release) {
    const shownBuild = isBuild(expectedBuild) ? expectedBuild : release.data.build;
    writeJson(path.join(root, 'skip.json'), { build: shownBuild });
  }
  // A paused worker can release the operation lock while waiting for a platform login.
  // A compatible retry of the same task keeps its engine even after another host updated.
  const task = readJson(path.join(root, 'tasks', taskId, 'status.json'));
  if (choice !== 'now' && task?.status === 'awaiting_platform_action' && isBuild(task.build)
      && task.build < local.data.build && task.build >= Math.max(local.data.min_supported_build, release?.data.min_supported_build || 0)) {
    local = await installed({ build: task.build });
  }
  const result = call(local.binary, ['start', taskId, ...(browser ? ['--browser', browser] : [])], local.data.package.format);
  if (choice === 'after' && view.update && result.ok) {
    queueDownload(view.update.build, taskId);
  }
  return result;
}

async function invoke(args) {
  const command = args[0];
  if (!['doctor', 'configure', 'prepare', 'auth', 'points', 'quote', 'status', 'cancel', 'export', 'settle'].includes(command)) {
    throw new LaunchError('INVALID_COMMAND', '采集器命令不受支持');
  }
  const local = await installed();
  if (!local) throw new LaunchError('INSTALL_REQUIRED', '请先安装采集器');
  const result = call(local.binary, args, local.data.package.format);
  if (command === 'status' && result.ok && terminal.has(result.status)) {
    // A later status call also completes the handoff if the original host stopped the worker.
    try {
      const cached = readJson(feedFile);
      if (cached) {
        const data = verify(cached);
        if (data.build > local.data.build && data.protocol === compatibleProtocol && !isSkipped(data.build)) {
          queueDownload(data.build, args[1]);
        }
      }
    } catch { /* Update availability does not affect the task receipt. */ }
  }
  return result;
}

async function main() {
  if (!target) throw new LaunchError('UNSUPPORTED_SYSTEM', '采集器支持 macOS Apple Silicon、macOS Intel 和 Windows x64');
  trust = readJson(path.join(__dirname, '..', 'references', 'release-trust.json'));
  if (!trust || typeof trust.manifest_base !== 'string' || !Array.isArray(trust.download_origins)
    || !trust.public_keys || !Object.keys(trust.public_keys).length) {
    throw new LaunchError('RELEASE_CONFIG_REQUIRED', '缺少独立采集器的签名发布配置');
  }
  const [command, ...args] = process.argv.slice(2);
  if (command === 'check') return checkOnEntry(args.includes('--show-skipped'));
  if (command === '_deferred') return deferred(Number(args[0]), args[1]);
  if (command === 'install') return install(Number(args[0]));
  if (command === 'skip') {
    const build = Number(args[0]);
    if (!isBuild(build)) throw new LaunchError('SELECT_VERSION', '请选择要跳过的 build');
    writeJson(path.join(root, 'skip.json'), { build });
    return { ok: true, status: 'skipped', build };
  }
  if (command === 'start') return start(args[0], args[1] === '-' ? null : args[1], args[2], Number(args[3]));
  if (command === 'invoke') return invoke(args);
  throw new LaunchError('INVALID_COMMAND', '请使用 check、install、start 或 invoke');
}

main().then(data => {
  console.log(JSON.stringify(data));
  // PLATFORM_ACTION_REQUIRED is an expected interactive handoff, not a command crash.
  process.exitCode = (data.ok || data.code === 'PLATFORM_ACTION_REQUIRED') ? 0 : 1;
}).catch(error => {
  const data = error instanceof LaunchError ? error.result
    : { ok: false, code: 'LAUNCHER_FAILED', error: '采集器启动器操作失败', kind: error.name };
  console.log(JSON.stringify(data));
  process.exitCode = 1;
});
