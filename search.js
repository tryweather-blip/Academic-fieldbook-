/* Adapted from Offline PWA Notes, src/utils/searchEngine.js (MIT).
   Upstream copyright (c) 2024 Offline Notes App Contributors.
   https://github.com/Mani9006/offline-pwa-notes
   See LICENSE-UPSTREAM.txt. Passage search, AND/OR and offsets are new. */
(function(root){
root.AcademicSearch=(function buildSearch(){
'use strict';
function escapeRegex(string){return string.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')}
function wholeWordPattern(terms,global=false){
 const values=[...new Set(terms.filter(Boolean))].sort((a,b)=>b.length-a.length);
 if(!values.length)return null;
 const word='[\\p{L}\\p{M}\\p{N}_]';
 return new RegExp('(?<!'+word+')(?:'+values.map(escapeRegex).join('|')+')(?!'+word+')',global?'giu':'iu');
}
function parseSearchQuery(query){
 const terms=[],excludedTerms=[],phrases=[];
 const tokens=query.match(/-?"[^"]+"|[^\s"]+/g)||[];
 let any=false;
 for(const token of tokens){
 if(token==='OR'){any=true;continue;}if(token==='AND')continue;
 const negative=token.startsWith('-');let value=negative?token.slice(1):token;
 if(!value)continue;
 const quoted=value.startsWith('"')&&value.endsWith('"');
 value=(quoted?value.slice(1,-1):value).toLowerCase();
 if(!value)continue;
 (negative?excludedTerms:quoted?phrases:terms).push(value);
 }
 return {terms,excludedTerms,phrases,any};
}
function passages(text){
 const out=[],pattern=/\S[\s\S]*?(?=\n\s*\n|$)/g;let m;
 while((m=pattern.exec(text))!==null){
 const end=m.index+m[0].length;let i=m.index;
 while(i<end){
 let j=Math.min(i+1250,end);
 if(j<end){
 let k=j;while(k>i+500&&!/\s/.test(text[k]))k--;
 if(k>i+500)j=k;
 else{while(j<end&&!/\s/.test(text[j]))j++;}
 }
 out.push({start:i,end:j,text:text.slice(i,j)});
 if(j===end)break;
 let next=Math.max(i+1,j-160);
 // Never start an overlapping passage in the middle of a word.
 while(next<j&&!/\s/.test(text[next-1]))next++;
 while(next<end&&/\s/.test(text[next]))next++;
 i=next;
 }
 }
 return out;
}
function search(resources,query,mode='all',limit=200){
 const q=parseSearchQuery(query.trim()),positives=[...q.terms,...q.phrases];
 if(!positives.length)return {hits:[],total:0,terms:positives};
 const include=positives.map(t=>wholeWordPattern([t],true)),exclude=q.excludedTerms.map(t=>wholeWordPattern([t]));
 let hits=[],total=0;const any=mode==='any'||q.any;
 for(const doc of resources){for(const p of passages(doc.content||'')){
 if(exclude.some(re=>re.test(p.text)))continue;
 const counts=include.map(re=>{re.lastIndex=0;return [...p.text.matchAll(re)].length});
 const matched=counts.filter(n=>n>0);
 if(any?!matched.length:matched.length!==positives.length)continue;
 const score=matched.length*10+matched.reduce((sum,n)=>sum+Math.min(5,n),0);
 total++;hits.push({id:doc.id,start:p.start,end:p.end,text:p.text,score});
 }}
 hits.sort((a,b)=>b.score-a.score||a.start-b.start);
 return {hits:hits.slice(0,limit),total,terms:positives};
}
return {parseSearchQuery,passages,search,wholeWordPattern};
})();
})(typeof window==='undefined'?globalThis:window);
