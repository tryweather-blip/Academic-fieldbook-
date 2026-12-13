from playwright.sync_api import sync_playwright,expect
import json, pathlib, subprocess, time, tempfile, os
root=pathlib.Path(__file__).resolve().parents[1]; port=8765
p=subprocess.Popen(['python','-m','http.server',str(port),'--bind','127.0.0.1'],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
  ctx=browser.new_context(viewport={'width':1366,'height':900});page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());page.goto(f'http://127.0.0.1:{port}/');expect(page.locator('#status')).to_contain_text('Offline cache ready',timeout=20000)
  assert page.locator('#tree .lesson').count()==24
  assert page.locator('#tree details').count()==2
  # Representative resources follow the actual Unit 4 JSON heading and verse format.
  num='Numbers 9, 11–14, 16–17, 20–25 (King James Version)\n\nNumbers 12\n\n12:1 And Miriam and Aaron spake against Moses because of the Ethiopian woman whom he had married: for he had married an Ethiopian woman.'
  ex='Exodus 31–34, 40 (King James Version)\n\nExodus 40\n\n40:34 Then a cloud covered the tent of the congregation, and the glory of the Lord filled the tabernacle.\n\n40:35 And Moses was not able to enter into the tent of the congregation, because the cloud abode thereon, and the glory of the Lord filled the tabernacle.'
  mismatch='Exodus 40 (King James Version)\n\nExodus 40\n\n40:34 Then a cloud covered the tent of the congregation, and the fabricated glory of the Lord filled the tabernacle.'
  def res(title,content,type='Required reading'):return dict(title=title,type=type,source='',content=content)
  def import_unit(course,unit,resources):
   b=json.dumps(dict(format='academic-fieldbook-unit',version=1,course=course,unit=unit,resources=resources)).encode()
   page.locator('#unitFile').set_input_files(dict(name='unit.json',mimeType='application/json',buffer=b));expect(page.locator('#notice')).to_contain_text('Imported',timeout=20000)
  def openr(title):page.locator('#tree .resource').filter(has_text=title).first.click()
  import_unit('Old Testament Survey','Unit 4',[res('Numbers 9, 11–14, 16–17, 20–25 (KJV)',num),res('Exodus 31–34, 40 (KJV)',ex),res('Exodus 40 altered (KJV)',mismatch),res('Notes','Private study note.\n\n'+num,'Personal notes')])
  openr('Numbers 9, 11–14, 16–17, 20–25 (KJV)');expect(page.locator('.academic-word').filter(has_text='Ethiopian')).to_have_count(2,timeout=20000);assert page.locator('.reader').text_content()==num
  page.locator('.academic-word').filter(has_text='Ethiopian').first.click();expect(page.locator('#wordStudy')).to_contain_text('H3571');expect(page.locator('#wordStudy')).to_contain_text('Cushite woman');expect(page.locator('#wordStudy')).to_contain_text('H3569');expect(page.locator('#wordStudy')).to_contain_text('Cushite')
  page.locator('#wordStudy [data-lex-id="H3569"]').first.click();expect(page.locator('#wordStudy .badge')).to_have_text('H3569');expect(page.locator('#wordStudy')).to_contain_text('descendant of Cush');page.locator('#wordStudy [data-study-back]').click();expect(page.locator('#wordStudy .badge')).to_have_text('H3571');page.locator('#wordStudy [data-study-close]').click();assert page.locator('.reader').text_content()==num
  page.locator('.academic-verse').click();expect(page.locator('#wordStudy')).to_contain_text('Numbers 12:1');expect(page.locator('#wordStudy')).to_contain_text('Cushite');page.locator('#wordStudy [data-study-close]').click();print('PASS: both Ethiopian phrase tags, original form, lexical root, verse study, reading preserved',flush=True)
  openr('Exodus 31–34, 40 (KJV)');expect(page.locator('.academic-word').filter(has_text='glory')).to_have_count(2);page.locator('.academic-word').filter(has_text='glory').first.click();expect(page.locator('#wordStudy .badge')).to_have_text('H3519');expect(page.locator('#wordStudy')).to_contain_text('H3513');page.locator('#wordStudy [data-concordance="H3519"]').click();expect(page.locator('#concordance')).to_contain_text('distinct verses');page.locator('#concordance [data-bible-ref]').first.click();expect(page.locator('#wordStudy')).to_contain_text('KJV phrase associations');page.locator('#wordStudy [data-study-back]').click();expect(page.locator('#wordStudy .badge')).to_have_text('H3519');page.locator('#wordStudy [data-study-close]').click();assert page.locator('.reader').text_content()==ex
  openr('Exodus 40 altered (KJV)');page.wait_for_timeout(400);assert page.locator('.academic-word').count()==0;assert page.locator('.reader').text_content()==mismatch
  openr('Notes');page.wait_for_timeout(200);assert page.locator('.academic-word').count()==0
  page.locator('#query').fill('"the glory"');page.locator('#search').click();page.locator('#workspace .card').filter(has_text='Exodus 31–34, 40 (KJV)').first.get_by_text('Open in context').click();expect(page.locator('.academic-word').filter(has_text='glory')).to_have_count(2);assert ''.join(page.locator('.reader mark').all_text_contents()).lower()=='the glorythe glory';assert page.locator('.reader').text_content()==ex;print('PASS: Exodus H3519, root, concordance, cited verse, text preservation, mismatch protection, search highlight',flush=True)
  # Future units and different courses use the same reference data.
  import_unit('Old Testament Survey','Unit 6',[res('Exodus 40 (KJV)',ex)]);openr('Exodus 40 (KJV)');expect(page.locator('.academic-word').filter(has_text='glory')).to_have_count(2)
  john='John 3 (King James Version)\n\nJohn 3\n\n3:8 The wind bloweth where it listeth, and thou hearest the sound thereof, but canst not tell whence it cometh, and whither it goeth: so is every one that is born of the Spirit.'
  import_unit('New Testament Survey','Unit 1',[res('John 3 (KJV)',john)]);openr('John 3 (KJV)');expect(page.locator('.academic-word').filter(has_text='The wind')).to_have_count(1);page.locator('.academic-word').filter(has_text='The wind').click();expect(page.locator('#wordStudy')).to_contain_text('Phrase association');page.locator('#wordStudy [data-lex-id="G4151"]').click();expect(page.locator('#wordStudy .badge')).to_have_text('G4151');expect(page.locator('#wordStudy')).to_contain_text('G4154');expect(page.locator('#wordStudy')).to_contain_text('Thayer');page.locator('#wordStudy [data-study-close]').click();assert page.locator('.reader').text_content()==john
  # Reference Mode intentionally forbids external reference material.
  page.locator('#mode').click();openr('John 3 (KJV)');assert page.locator('.academic-word').count()==0;assert not page.locator('#bibleSetup').is_visible();page.locator('#mode').click();openr('John 3 (KJV)');expect(page.locator('.academic-word').filter(has_text='The wind')).to_have_count(1);print('PASS: Unit 6 automatic association, second course Greek multi-tag lookup, Reference Mode isolation',flush=True)
  # Personal backup excludes reference data and remains compatible with v0.3.
  with page.expect_download() as dl:page.locator('#backup').click()
  backup=json.loads(pathlib.Path(dl.value.path()).read_text());assert backup['version']==1 and len(backup['resources'])==6;assert set(backup)=={'version','courses','lessons','resources'}
  page.locator('#bibleSetup').click();page.locator('#prepareBible').click();expect(page.locator('#offlineStatus')).to_contain_text('Offline reference data ready',timeout=120000);page.locator('#verifyBible').click();expect(page.locator('#offlineStatus')).to_contain_text('Passed:',timeout=90000);page.locator('#settingsClose').click();print('PASS: all offline data prepared and verified; backup excludes reference data',flush=True)
  # Deliberately corrupt valid JSON and delete one file from the real browser reference database.
  page.evaluate("""async () => {
    const db=await new Promise((resolve,reject)=>{const r=indexedDB.open('fieldbook-reference-v1',1);r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error)});
    await new Promise((resolve,reject)=>{const t=db.transaction('files','readwrite'),s=t.objectStore('files');s.put(new Blob(['[]']),'2026-10-29.2/books/65.json');s.delete('2026-10-29.2/lex/H35.json');t.oncomplete=resolve;t.onerror=()=>reject(t.error)});
    db.close();
  }""")
  page.locator('#bibleSetup').click();ctx.set_offline(True);page.locator('#verifyBible').click();expect(page.locator('#offlineStatus')).to_contain_text('2 missing or damaged file',timeout=90000)
  ctx.set_offline(False);requests=[];page.on('request',lambda r:requests.append(r.url) if '/bible-data/' in r.url else None)
  page.locator('#prepareBible').click();expect(page.locator('#offlineStatus')).to_contain_text('2 downloaded or repaired',timeout=90000)
  assert sorted(set(u.split('/bible-data/')[1] for u in requests))==['books/65.json','lex/H35.json'],requests
  ctx.set_offline(True);page.locator('#verifyBible').click();expect(page.locator('#offlineStatus')).to_contain_text('all 415 reference files',timeout=90000);page.locator('#settingsClose').click()
  print('PASS: real IndexedDB damage detected offline; only two damaged/missing files repaired; full offline verification',flush=True)
  ctx.set_offline(True);page.reload();expect(page.locator('#status')).to_contain_text('Offline cache ready',timeout=20000);page.locator('#tree .lesson').filter(has_text='Unit 4').first.click();openr('Numbers 9, 11–14, 16–17, 20–25 (KJV)');expect(page.locator('.academic-word').filter(has_text='Ethiopian')).to_have_count(2);page.locator('.academic-word').filter(has_text='Ethiopian').first.click();expect(page.locator('#wordStudy')).to_contain_text('Cushite woman');page.locator('#wordStudy [data-study-close]').click()
  # Restore using version 1 backup offline.
  page.locator('#restoreFile').set_input_files(dict(name='backup.json',mimeType='application/json',buffer=json.dumps(backup).encode()));expect(page.locator('#notice')).to_have_text('Backup restored.');assert not errors,errors;print('PASS: disconnected reload and Hebrew lookup; backup restore; no uncaught browser errors',flush=True)
  browser.close()
finally:p.terminate()
