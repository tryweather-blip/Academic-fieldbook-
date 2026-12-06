"""Test the actual v0.3 -> v0.4 service worker and IndexedDB upgrade at the same origin."""
import io, json, os, pathlib, shutil, subprocess, tarfile, tempfile
from playwright.sync_api import sync_playwright, expect

root=pathlib.Path(__file__).resolve().parents[1]
baseline='65a081f0f5a4548ea853bdc3e25c905e401578b4'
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
            expect(page.locator('footer')).to_contain_text('v0.3')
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
            expect(page.locator('footer')).to_contain_text('v0.4',timeout=20000)
            expect(page.locator('#status')).to_contain_text('Offline cache ready',timeout=20000)
            assert backup()==before,'Existing academic database changed during upgrade'
            page.locator('#tree .lesson').filter(has_text='Unit 4').first.click()
            page.locator('#tree .resource').filter(has_text='Numbers 12 (KJV)').first.click()
            expect(page.locator('.academic-word').filter(has_text='Ethiopian')).to_have_count(2,timeout=20000)
            assert page.locator('.reader').text_content()==reading
            page.locator('.academic-word').filter(has_text='Ethiopian').first.click()
            expect(page.locator('#wordStudy')).to_contain_text('Cushite woman')
            browser.close()
            print('PASS: actual v0.3 service worker and IndexedDB upgrade, exact backup retained, existing reading becomes clickable',flush=True)
    finally:
        server.terminate()
