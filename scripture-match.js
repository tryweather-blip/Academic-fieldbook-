// A conservative display-only link from a structured, explicitly labelled KJV resource.
// No resource content is changed and no English-to-original-language alignment is guessed.
const words=s=>[...String(s).matchAll(/[\p{L}\p{M}\p{N}]+(?:['’][\p{L}\p{M}\p{N}]+)*/gu)].map(m=>({text:m[0],key:m[0].normalize('NFC').toLowerCase().replace(/’/g,"'"),start:m.index,end:m.index+m[0].length}));
export function chapterHeading(text,catalog){
 const m=/^\s*([1-3]?\s*[A-Za-z]+(?:\s+[A-Za-z]+)*)\s+(\d+)\s*$/.exec(text);
 if(!m)return null;const name=m[1].toLowerCase().replace(/\s+/g,' '),chapter=Number(m[2]);
 const book=catalog.books.find(b=>[b.name,...(b.name==='Psalms'?['Psalm']:[])].some(n=>n.toLowerCase()===name));
 return book&&chapter>=1&&chapter<=book.verses.length?{book:book.id,chapter}:null;
}
export function eligible(r){return ['Required reading','Supplementary reading'].includes(r.type)&&/\((?:KJV|King James Version)\)\s*$/i.test(r.title.trim())}
export function verseParts(text,chapter){
 const m=/^(\s*(\d+):(\d+)\s+)([\s\S]+)$/.exec(text);if(!m||Number(m[2])!==chapter)return null;
 return {prefix:m[1],verse:Number(m[3]),body:m[4]};
}
export function alignVerse(body,tokens){
 const source=words(tokens.map(t=>t[0]).join('')),actual=words(body);
 if(!source.length||source.length!==actual.length||source.some((w,i)=>w.key!==actual[i].key))return null;
 // Group boundaries must not bisect words; if they do, leave the verse untagged.
 let start=0,i=0;const groups=[];
 for(const [index,t] of tokens.entries()){
  const end=start+t[0].length,begin=i;while(i<source.length&&source[i].start<end){if(source[i].start<start||source[i].end>end)return null;i++}
  if(i>begin&&t[1]?.length)groups.push({index,start:actual[begin].start,end:actual[i-1].end});
  start=end;
 }
 return i===source.length?groups:null;
}
