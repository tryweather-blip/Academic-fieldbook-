/* Unit package validation and non-destructive library migration. */
const UnitLibrary=(function makeUnitTools(){
const key=s=>s.trim().replace(/\s+/g,' ').toLowerCase();
const unitKey=s=>key(s).replace(/^lesson\s+(\d+)$/,'unit $1');
const normalized=s=>s.replace(/\s+/g,' ').trim();
const types=['Lecture transcript','Required reading','Supplementary reading','Lecture slides','Personal notes','Study summary'];
function isOT(c){return key(c.name).replace(/^bib\s*111\s*[-—–:]\s*/,'')==='old testament survey'}
function migrate(d,id){
 const lessons=d.lessons.map(l=>({...l,name:l.name.replace(/^lesson\s+(\d+)$/i,'Unit $1')}));
 const ot=d.courses.find(c=>c.id==='ot'&&isOT(c))||d.courses.find(isOT);
 if(ot){
 for(let n=1;n<=12;n++){if(!lessons.some(l=>l.courseId===ot.id&&unitKey(l.name)==='unit '+n)){let candidate='ot'+n;if(lessons.some(l=>l.id===candidate))candidate=id();lessons.push({id:candidate,courseId:ot.id,name:'Unit '+n})}}
 }
 const number=l=>{const m=/^unit (\d+)$/i.exec(l.name);return m?Number(m[1]):Infinity};
 // Sort numbered units in each course, keeping custom names and IDs.
 const ordered=d.courses.flatMap(c=>lessons.filter(l=>l.courseId===c.id).sort((a,b)=>number(a)-number(b)));
 return {...d,lessons:ordered};
}
function preparePackage(d,p,id){
 if(!p||p.format!=='academic-fieldbook-unit'||p.version!==1||typeof p.course!=='string'||!p.course.trim()||typeof p.unit!=='string'||!p.unit.trim()||!Array.isArray(p.resources)||!p.resources.length)throw Error('Invalid unit package. Choose an Academic Fieldbook unit JSON file, not a full backup.');
 const courseName=p.course.trim(),unitName=p.unit.trim().replace(/^lesson\s+(\d+)$/i,'Unit $1');
 if(p.resources.length>1000)throw Error('Package has too many resources.');
 const incoming=p.resources.map((r,i)=>{
 if(!r||typeof r.title!=='string'||!r.title.trim()||typeof r.content!=='string'||!r.content.trim()||!types.includes(r.type)||typeof (r.source??'')!=='string')throw Error('Invalid resource '+(i+1)+'. Nothing was imported.');
 return {title:r.title.trim(),type:r.type,source:(r.source??'').trim(),content:r.content};
 });
 let courses=d.courses.slice(),lessons=d.lessons.slice(),resources=d.resources.slice();
 let c=courses.find(c=>key(c.name)===key(courseName))|| (isOT({name:courseName})?courses.find(isOT):null);
 if(!c){c={id:id(),name:courseName};courses.push(c)}
 let l=lessons.find(l=>l.courseId===c.id&&unitKey(l.name)===unitKey(unitName));
 if(!l){l={id:id(),courseId:c.id,name:unitName};lessons.push(l)}
 let added=0,skipped=0,excluded=[];
 const seen=new Set(resources.filter(r=>r.lessonId===l.id).map(r=>normalized(r.content)));
 for(const r of incoming){const k=normalized(r.content);if(seen.has(k)){skipped++;excluded.push(r.title);continue}seen.add(k);resources.push({...r,id:id(),lessonId:l.id});added++;}
 return {state:migrate({...d,courses,lessons,resources},id),courseId:c.id,lessonId:l.id,courseName:c.name,unitName:l.name,added,skipped,excluded};
}
return {migrate,preparePackage};
})();
