"""Test the actual v0.4.1 -> v0.4.2 service worker and IndexedDB upgrade at the same origin."""
import io, json, os, pathlib, shutil, subprocess, tarfile, tempfile
from playwright.sync_api import sync_playwright, expect

root=pathlib.Path(__file__).resolve().parents[1]
baseline='f46fdfea3067be298b9c9901f28c5baae2b1cbbc'
with tempfile.TemporaryDirectory() as temp:
    site=pathlib.Path(temp)/'site';site.mkdir()
    raw=subprocess.check_output(['git','archive',baseline],cwd=root)
    with tarfile.open(fileobj=io.BytesIO(raw)) as tf:
        tf.extractall(site,filter='data')
    server=subprocess.Popen(['python','-m','http.server','8766','--bind','127.0.0.1'],cwd=site,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
            ctx=browser.new_context(viewport={'width':1200,'height':800})
            page=ctx.new_page()
            page.on('dialog',lambda d:d.accept())
            page.goto('http://127.0.0.1:8766/')
            expect(page.locator('footer')).to_contain_text('v0.4.1')
            expect(page.locator('#status')).to_contain_text('Offline cache ready',timeout=20000)
            page.evaluate('navigator.serviceWorker.ready')
            reading='Numbers 12 (King James Version)\n\nNumbers 12\n\n12:1 And Miriam and Aaron spake against Moses because of the Ethiopian woman whom he had married: for he had married an Ethiopian woman.'
            pkg=dict(format='academic-fieldbook-unit',version=1,course='Old Testament Survey',unit='Unit 4',resources=[dict(title='Numbers 12 (KJV)',type='Required reading',source='',content=reading),dict(title='Personal note',type='Personal notes',source='',content='Keep this note unchanged.')])
            page.locator('#unitFile').set_input_files(dict(name='legacy.json',mimeType='application/json',buffer=json.dumps(pkg).encode()))
            expect(page.locator('#notice')).to_contain_text('Imported')
            def backup():
                with page.expect_download() as dl:
                    page.locator('#backup').click()
                return json.loads(pathlib.Path(dl.value.path()).read_text())
            before=backup()
            assert len(before['resources'])==2
            # Prepare the existing reference database before upgrading.
            page.locator('#bibleSetup').click();page.locator('#prepareBible').click()
            expect(page.locator('#offlineStatus')).to_contain_text('Offline reference data ready',timeout=120000)
            page.locator('#settingsClose').click()
            for item in root.iterdir():
                if item.name in {'.git','.github','tests','research','scripts'}:continue
                if item.is_file():shutil.copy2(item,site/item.name)
                elif item.is_dir():shutil.copytree(item,site/item.name,dirs_exist_ok=True)
            # Ask the existing registration to install the new worker at the unchanged origin.
            page.evaluate("""async () => {
                const reg=await navigator.serviceWorker.ready;
                const changed=new Promise(resolve=>navigator.serviceWorker.addEventListener('controllerchange',resolve,{once:true}));
                await reg.update();
                await Promise.race([changed,new Promise((_,reject)=>setTimeout(()=>reject(Error('Service worker did not update')),30000))]);
            }""")
            page.reload()
            expect(page.locator('footer')).to_contain_text('v0.4.2',timeout=20000)
            expect(page.locator('#status')).to_contain_text('Offline cache ready',timeout=20000)
            after=backup()
            assert after['version']==before['version']==1 and after['resources']==before['resources']
            for c in before['courses']:
                assert any(all(x.get(k)==v for k,v in c.items()) for x in after['courses'])
            assert all(l in after['lessons'] for l in before['lessons'])
            assert len(after['courses'])==2 and len(after['lessons'])==24
            nt=next(c for c in after['courses'] if c['name']=='New Testament Survey')
            assert nt['configuration']['code']=='BIB 112' and nt['configuration']['edition']=='2026' and nt['configuration']['credits']==3
            assert [l['name'] for l in after['lessons'] if l['courseId']==nt['id']]==[f'Unit {n}' for n in range(1,13)]
            page.locator('#bibleSetup').click()
            ctx.set_offline(True)
            page.locator('#verifyBible').click()
            expect(page.locator('#offlineStatus')).to_contain_text('all 415 reference files',timeout=90000)
            page.locator('#settingsClose').click()
            print('PASS: existing v0.4.1 course/resource IDs preserved, New Testament 12 units initialized, existing reference storage verified offline',flush=True)
            page.locator('#tree .lesson').filter(has_text='Unit 4').first.click()
            page.locator('#tree .resource').filter(has_text='Numbers 12 (KJV)').first.click()
            expect(page.locator('.academic-word').filter(has_text='Ethiopian')).to_have_count(2,timeout=20000)
            assert page.locator('.reader').text_content()==reading
            page.locator('.academic-word').filter(has_text='Ethiopian').first.click()
            expect(page.locator('#wordStudy')).to_contain_text('Cushite woman')
            page.locator('#wordStudy [data-study-close]').click()
            config=dict(format='academic-fieldbook-course',version=1,course=dict(name='Future Course',institution='Christian Leaders Institute',code='TEST 123',credits=2,edition='2026',unitCount=7))
            def import_config(value):
                page.locator('#courseFile').set_input_files(dict(name='course.json',mimeType='application/json',buffer=json.dumps(value).encode()))
            import_config(config);expect(page.locator('#notice')).to_contain_text('7 new units added')
            snapshot=backup()
            assert len(snapshot['courses'])==3 and len(snapshot['lessons'])==31
            assert snapshot['resources']==before['resources']
            import_config(config);expect(page.locator('#notice')).to_contain_text('0 new units added');assert backup()==snapshot
            invalid=json.loads(json.dumps(config));invalid['course']['unitCount']=0
            import_config(invalid);expect(page.locator('#notice')).to_contain_text('Course import failed');assert backup()==snapshot
            page.locator('#mode').click();assert not page.locator('#importCourse').is_visible();page.locator('#mode').click()
            john='John 3 (King James Version)\n\nJohn 3\n\n3:8 The wind bloweth where it listeth, and thou hearest the sound thereof, but canst not tell whence it cometh, and whither it goeth: so is every one that is born of the Spirit.'
            ntpkg=dict(format='academic-fieldbook-unit',version=1,course='New Testament Survey',unit='Unit 1',resources=[dict(title='John 3 (KJV)',type='Required reading',source='',content=john)])
            page.locator('#unitFile').set_input_files(dict(name='nt.json',mimeType='application/json',buffer=json.dumps(ntpkg).encode()))
            expect(page.locator('#notice')).to_contain_text('Imported 1 resources')
            page.locator('#tree .resource').filter(has_text='John 3 (KJV)').click()
            expect(page.locator('.academic-word').filter(has_text='The wind')).to_have_count(1)
            page.locator('.academic-word').filter(has_text='The wind').click()
            page.locator('#wordStudy [data-lex-id="G4151"]').click()
            expect(page.locator('#wordStudy .badge')).to_have_text('G4151');page.locator('#wordStudy [data-study-close]').click()
            after_import=backup()
            assert len(after_import['courses'])==3 and len(after_import['lessons'])==31 and len(after_import['resources'])==3
            page.locator('#restoreFile').set_input_files(dict(name='backup.json',mimeType='application/json',buffer=json.dumps(after_import).encode()))
            expect(page.locator('#notice')).to_have_text('Backup restored.');assert backup()==after_import
            page.locator('#restoreFile').set_input_files(dict(name='legacy-backup.json',mimeType='application/json',buffer=json.dumps(before).encode()))
            expect(page.locator('#notice')).to_have_text('Backup restored.');restored=backup()
            assert restored['resources']==before['resources'] and len(restored['courses'])==2 and len(restored['lessons'])==24
            browser.close()
            print('PASS: offline course configuration and duplicate rejection, invalid config non-destructive, NT unit import and Greek lookup, version-1 backup restore including older backup',flush=True)
    finally:
        server.terminate()
