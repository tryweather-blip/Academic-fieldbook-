/* Adapted from Offline PWA Notes, src/utils/searchEngine.js (MIT).
   Upstream copyright (c) 2024 Offline Notes App Contributors.
   https://github.com/Mani9006/offline-pwa-notes
   See LICENSE-UPSTREAM.txt. Passage search, AND/OR and offsets are new. */
(function(root){
'use strict';
function escapeRegex(string) { return string.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
function parseSearchQuery(query) {
 const terms=[], excludedTerms=[], phrases=[];
 const tokens=query.match(/-?"[^"]+"|[^\s"]+/g)||[];
 let any=false;
 for (const token of tokens) {
  if(token==='OR'){any=true;continue;} if(token==='AND')continue;
  let negative=token.startsWith('-'); let value=(negative?token.slice(1):token);
  if(!value)continue;
  let quoted=value.startsWith('"')&&value.endsWith('"');
  value=(quoted?value.slice(1,-1):value).toLowerCase();
  if(!value)continue;
  (negative?excludedTerms:quoted?phrases:terms).push(value);
 }
 return {terms,excludedTerms,phrases,any};
}
function passages(text){
 // Preserve original offsets and text; break long paragraphs at word boundaries.
 const out=[]; const pattern=/\S[\s\S]*?(?=\n\s*\n|$)/g; let m;
 while((m=pattern.exec(text))!==null){let start=m.index;let end=start+m[0].length;let i=start;
  while(i<end){let j=Math.min(i+1250,end);if(j<end){const k=text.lastIndexOf(' ',j);if(k>i+500)j=k;} out.push({start:i,end:j,text:text.slice(i,j)});if(j===end)break;i=Math.max(i+1,j-160);}
 }
 return out;
}
function search(resources,query,mode='all',limit=200){
 const q=parseSearchQuery(query.trim());const positives=[...q.terms,...q.phrases];if(!positives.length)return {hits:[],total:0,terms:positives};
 let hits=[], total=0; const any=mode==='any'||q.any;
 for(const doc of resources){for(const p of passages(doc.content||'')){
 const lower=p.text.toLowerCase();if(q.excludedTerms.some(t=>lower.includes(t)))continue;
 const matched=positives.filter(t=>lower.includes(t));if(any?!matched.length:matched.length!==positives.length)continue;
 let score=matched.length*10;for(const t of matched){score+=Math.min(5,(lower.match(new RegExp(escapeRegex(t),'g'))||[]).length);}
 total++; hits.push({id:doc.id,start:p.start,end:p.end,text:p.text,score});
 }}
 hits.sort((a,b)=>b.score-a.score||a.start-b.start);return {hits:hits.slice(0,limit),total,terms:positives};
}
root.AcademicSearch={parseSearchQuery,passages,search};
})(typeof window==='undefined'?globalThis:window);
