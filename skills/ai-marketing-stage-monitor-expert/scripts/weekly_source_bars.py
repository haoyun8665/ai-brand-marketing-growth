"""Render ranked citation counts, with each share using all observed citations."""
from html import escape

def render_source_bars(sites,total):
    if not total:return '<p class="data-note">本期无有效链接引用。</p>'
    rows=sorted(sites,key=lambda s:-s['引用次数'])[:10]
    maximum=max((r['引用次数']for r in rows),default=1)
    body='<div class="source-bars" style="margin:14px 0 28px">'
    body+='<p class="data-note">条长对比引用次数，占比以全部'+str(total)+'次引用计算。</p>'
    body+='<ol id="sources-top10" aria-label="高收录信源前十名" style="list-style:none;margin:0;padding:0">'
    for rank,row in enumerate(rows,1):
        name=escape(row['中文站名'],quote=True);count=row['引用次数'];share=100*count/total;width=100*count/maximum
        body+='<li class="source-bar-row" data-source="'+name+'" data-citations="'+str(count)+'" data-total="'+str(total)+'" style="display:grid;grid-template-columns:24px minmax(0,1fr);gap:12px;padding:12px 0;border-bottom:1px solid #e7ede3">'
        body+='<span style="font-size:11px;line-height:24px;color:#927c53;font-variant-numeric:tabular-nums">'+str(rank).zfill(2)+'</span><div style="min-width:0">'
        body+='<div style="display:flex;align-items:baseline;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:8px"><span style="font-size:13px;line-height:24px;color:#315e43">'+name+'</span>'
        body+='<span style="display:flex;align-items:baseline;gap:14px;white-space:nowrap;font-variant-numeric:tabular-nums"><span style="font-size:12px;color:#315e43">'+str(count)+'<span style="font-size:10px;color:#7b8b7b"> 次</span></span><span style="font-size:11px;color:#7b8b7b;min-width:46px;text-align:right">'+f'{share:.2f}%</span></span></div>'
        body+='<div aria-hidden="true" style="height:7px;border-radius:4px;overflow:hidden;background:#edf2e9"><div class="source-bar-fill" style="height:100%;width:'+f'{width:.6f}'+'%;border-radius:4px;background:#4f805e"></div></div></div></li>'
    return body+'</ol></div>'
