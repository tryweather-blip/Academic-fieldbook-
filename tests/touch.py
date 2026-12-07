"""Touch acceptance for a long, multi-chapter KJV resource in a tablet viewport."""
from playwright.sync_api import sync_playwright, expect
import json, os, pathlib, subprocess
root=pathlib.Path(__file__).resolve().parents[1]
server=subprocess.Popen(['python','-m','http.server','8767','--bind','127.0.0.1'],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
  ctx=browser.new_context(viewport={'width':1280,'height':800},screen={'width':1280,'height':800},has_touch=True,is_mobile=True,device_scale_factor=2)
  page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());page.goto('http://127.0.0.1:8767/')
  expect(page.locator('#status')).to_contain_text('Offline cache ready',timeout=20000)
  title='Numbers 9, 11–14, 16–17, 20–25 (KJV)'
  selected=[9,11,12,13,14,16,17,20,21,22,23,24,25]
  book=json.loads((root/'bible-data/books/3.json').read_text())
  parts=[title.replace('(KJV)','(King James Version)')]
  verse_count=0
  for chapter in selected:
   parts.append(f'Numbers {chapter}')
   for verse in book[chapter-1]:
    text=''.join(t[0] for t in verse['t'])
    parts.append(f"{chapter}:{verse['v']} {text}")
    verse_count+=1
  reading='\n\n'.join(parts)
  pkg=dict(format='academic-fieldbook-unit',version=1,course='Old Testament Survey',unit='Unit 4',resources=[dict(title=title,type='Required reading',source='',content=reading)])
  page.locator('#unitFile').set_input_files(dict(name='unit.json',mimeType='application/json',buffer=json.dumps(pkg).encode()))
  expect(page.locator('#notice')).to_contain_text('Imported',timeout=20000)
  page.locator('#tree .resource').filter(has_text=title).first.tap()
  expect(page.locator('.bible-link-status')).to_contain_text(f'{verse_count} linked verses',timeout=60000)
  assert page.locator('.reader').text_content()==reading
  verse=page.locator('.academic-verse').filter(has_text='12:1 ').first
  expect(verse).to_have_attribute('role','button')
  verse.tap()
  expect(page.locator('#wordStudy')).to_contain_text('Numbers 12:1')
  page.locator('#wordStudy [data-study-close]').tap()
  word=verse.locator('..').locator('.academic-word').filter(has_text='Ethiopian').first
  expect(word).to_have_css('user-select','none')
  word.tap()
  expect(page.locator('#wordStudy')).to_contain_text('H3571')
  expect(page.locator('#wordStudy')).to_contain_text('Cushite woman')
  page.locator('#wordStudy [data-study-close]').tap()
  page.locator('#query').fill('Ethiopian woman');page.locator('#search').tap()
  page.locator('#workspace .card').filter(has_text=title).first.get_by_text('Open in context').tap()
  expect(page.locator('.bible-link-status')).to_contain_text(f'{verse_count} linked verses',timeout=60000)
  page.locator('.academic-verse').filter(has_text='12:1 ').first.locator('..').locator('.academic-word').filter(has_text='Ethiopian').first.tap()
  expect(page.locator('#wordStudy')).to_contain_text('H3571')
  page.locator('#wordStudy [data-study-close]').tap()
  assert not errors,errors
  browser.close()
  print(f'PASS: tablet touch emulation, {verse_count} verses across 13 chapters, verse-number tap, phrase tap, search-context tap, preserved reading',flush=True)
finally:
 server.terminate()
