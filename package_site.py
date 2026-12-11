"""Package the built static site only, without development files or original oversized assets."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json
import os
root=Path(__file__).parent
production=['index.html','404.html','styles.css','enhancements.css','catalog.js','app.js','search.js','whatsapp.js','measurement.js','theme.js','scene.js','favicon.ico','site.webmanifest','robots.txt','sitemap.xml','llms.txt','llms-full.txt','study-a-price-reads-2026-12-10.csv','_headers','_redirects','googleade07204a5ea7ade.html','google536a56061139b8cf.html']
if os.environ.get('INCLUDE_ADMIN') == '1':
    production += ['admin/index.html','admin/admin.js','admin/admin.css']
production += ['CNAME', '.nojekyll']
production += [json.loads((root/'data/indexnow.json').read_text())['key']+'.txt']
production += [p.relative_to(root).as_posix() for folder in ['products','about','privacy','terms','refund-policy','faq','categories','use-cases','compare','alternatives','guides','pricing','blog','buy-ai-tools-in-pakistan','how-to-buy-chatgpt-plus-in-pakistan','best-ai-tools-for-students-pakistan','ai-video-editing-tools-pakistan','ai-image-generator-subscriptions-pakistan'] for p in (root/folder).rglob('*.html')]
production += ['assets/'+name for name in ['brand-emblem.webp','brand-icon.webp','brand-wordmark.webp','hero-logo-3d.webp','hero-logo-3d-mobile.webp','icon-32.png','icon-48.png','icon-180.png','icon-192.png','icon-512.png','og-image.webp','og-image.jpg','og-image.png','cheap-ai-tools-for-students-pakistan.webp','social-card.jpg','product-logo-sources.json']]
production += [p.relative_to(root).as_posix() for p in (root/'assets/categories').glob('*.svg')]
logos=json.loads((root/'assets/product-logo-sources.json').read_text(encoding='utf-8'))
production += [item['path'] for item in logos.values()]
with ZipFile(root/'ai-tools-zone.zip','w',ZIP_DEFLATED) as archive:
    for file in dict.fromkeys(production):
        assert (root/file).is_file(), file
        archive.write(root/file,file)
print(json.dumps({'archive':'ai-tools-zone.zip','size_bytes':(root/'ai-tools-zone.zip').stat().st_size,'production_files':len(set(production)),'domain':'https://aitoolszone.tech'},indent=2))
