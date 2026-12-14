import fs from 'node:fs/promises';
import path from 'node:path';
import {Workbook, SpreadsheetFile} from '@oai/artifact-tool';
// node build_watchlist.mjs watchlist.json papers.jsonl output.xlsx [preview-dir]
const [watchPath,paperPath,outPath,previewDir]=process.argv.slice(2);
if(!outPath)throw new Error('Expected watchlist.json papers.jsonl output.xlsx [preview-dir]');
const watch=JSON.parse(await fs.readFile(watchPath,'utf8'));
const papers=(await fs.readFile(paperPath,'utf8')).split(/\r?\n/).filter(Boolean).map(JSON.parse);
const rank={'重点相关':0,'高度相关':1,'相关':2};
const authors=[...watch.authors].sort((a,b)=>(rank[a.relevance_level]??3)-(rank[b.relevance_level]??3));
const institutions=new Map(watch.institutions.map(i=>[i.id,i]));
const matches=(p,a)=>p.author_ids?.length?p.author_ids.includes(a.id):(p.authors||[]).some(n=>[a.name,...(a.aliases||[])].includes(n));
const parent=new Map();
function find(x){if(!parent.has(x))parent.set(x,x);if(parent.get(x)!==x)parent.set(x,find(parent.get(x)));return parent.get(x);}
for(const p of papers){if(!p.canonical_id)throw new Error('Missing canonical_id');for(const id of p.aliases||[])parent.set(find(id),find(p.canonical_id));}
const stats=authors.map(a=>{
 const groups=new Map();
 for(const p of papers){if(!matches(p,a))continue;const id=find(p.canonical_id);groups.set(id,[...(groups.get(id)||[]),p]);}
 const entries=[...groups.values()].map(group=>{
  const p=group[group.length-1],versions=group.flatMap(x=>[x,...(x.versions||[])]);
  return {id:find(p.canonical_id),title:p.title.replace(/\s+/g,' ').trim(),userRead:versions.some(v=>v.user_read===true),agentRead:versions.some(v=>['fulltext_read','report_ready'].includes(v.agent_status))};
 });
 return {author:a,read:entries.filter(p=>p.userRead),agentCount:entries.filter(p=>p.agentRead).length};
});
const wb=Workbook.create(),main=wb.worksheets.add('作者与已读文章'),info=wb.worksheets.add('作者资料');
const n=authors.length,last=n+4;
function style(sheet,range){sheet.showGridLines=false;sheet.getRange(range).format={font:{name:'Arial',size:11,color:'#000000'},fill:'#FFFFFF',wrapText:true,verticalAlignment:'center'};}
style(main,`A1:F${last}`);style(info,`A1:H${n+1}`);
main.getRange('B2').values=[['科研作者关注库']];main.getRange('B2').format.font={name:'Arial',size:14,bold:true,color:'#000000'};main.getRange('B2').format.wrapText=false;
main.getRange('D2').values=[['颜色越深，相关性越高']];main.getRange('F2').values=[[`更新：${watch.updated_at||''}`]];
main.getRange('A1:F1').format.rowHeight=8;main.getRange('A2:F2').format.rowHeight=28;main.getRange('A3:F3').format.rowHeight=8;
main.getRange('A4:F4').values=[['相关程度','英文名','中文名','机构','用户已读篇数','用户已读文章']];
const rows=stats.map(({author:a,read})=>{
 const titles=read.map((p,i)=>`${i+1}. ${p.title}`).join('\n');
 if(titles.length>32767)throw new Error(`Excel cell limit exceeded: ${a.id}`);
 return [a.relevance_level||'',a.name,a.name_zh||'',a.institution_ids.map(id=>institutions.get(id)?.name_zh||institutions.get(id)?.name||id).join('\n'),null,titles];
});
if(n)main.getRange(`A5:F${last}`).values=rows;
for(let i=0;i<n;i++){
 const r=i+5;
 main.getRange(`E${r}`).formulas=[[`=IF(F${r}="",0,LEN(F${r})-LEN(SUBSTITUTE(F${r},CHAR(10),""))+1)`]];
 const listLines=stats[i].read.reduce((sum,p)=>sum+Math.ceil((p.title.length+3)/72),0);
 const instLines=rows[i][3].split('\n').reduce((sum,t)=>sum+Math.ceil(t.replace(/[\u3400-\u9fff]/g,'xx').length/42),0);
 main.getRange(`A${r}:F${r}`).format.rowHeight=Math.max(48,Math.max(listLines,instLines)*16+18);
}
for(const [col,width] of Object.entries({A:88,B:205,C:80,D:285,E:100,F:585}))main.getRange(`${col}1:${col}${last}`).format.columnWidthPx=width;
if(n){
 main.getRange(`E5:E${last}`).setNumberFormat('0');main.getRange(`E5:E${last}`).format.horizontalAlignment='center';main.getRange(`B5:C${last}`).format.font.bold=true;
 main.getRange(`F5:F${last}`).format.verticalAlignment='center';
}
info.getRange('A1:H1').values=[['英文名','中文名','邮箱','主页','机构英文名','完成研读篇数','研究关联','中文名来源']];
if(n)info.getRange(`A2:H${n+1}`).values=stats.map(({author:a,agentCount})=>[a.name,a.name_zh||'',(a.emails||[]).map(e=>e.address).join('\n'),(a.urls||[]).join('\n'),a.institution_ids.map(id=>institutions.get(id)?.name||id).join('\n'),agentCount,a.relevance_reason||'',a.name_zh_source||'']);
for(const [col,width] of Object.entries({A:205,B:80,C:250,D:360,E:480,F:115,G:350,H:500}))info.getRange(`${col}1:${col}${n+1}`).format.columnWidthPx=width;
if(n){info.getRange(`A2:H${n+1}`).format.rowHeight=100;info.getRange(`F2:F${n+1}`).setNumberFormat('0');}
for(const [sheet,range,header,name] of [[main,`A4:F${last}`,'A4:F4','AuthorsTable'],[info,`A1:H${n+1}`,'A1:H1','AuthorDetails']]){
 if(n){const t=sheet.tables.add(range,true,name);t.style='TableStyleLight1';t.showBandedColumns=false;t.showFilterButton=true;}
 sheet.getRange(header).format={fill:'#E8E8E8',font:{name:'Arial',size:11,bold:true,color:'#000000'},horizontalAlignment:'center',verticalAlignment:'center',wrapText:true,rowHeight:32,borders:{bottom:{style:'medium',color:'#000000'}}};
 sheet.getRange(range).format.borders={insideHorizontal:{style:'thin',color:'#DDDDDD'}};
}
if(n)for(const [label,fill,color] of [['重点相关','#355F47','#FFFFFF'],['高度相关','#55775E','#FFFFFF'],['相关','#E7F0E4','#294B35']])main.getRange(`B5:C${last}`).conditionalFormats.addCustom(`$A5="${label}"`,{fill,font:{bold:true,color}});
main.freezePanes.freezeRows(4);main.freezePanes.freezeColumns(3);info.freezePanes.freezeRows(1);info.freezePanes.freezeColumns(2);
wb.recalculate();
const counts=n?main.getRange(`E5:E${last}`).values:[];
stats.forEach((s,i)=>{if(counts[i][0]!==s.read.length)throw new Error(`Count/list mismatch ${s.author.id}`);});
await fs.mkdir(path.dirname(outPath),{recursive:true});await(await SpreadsheetFile.exportXlsx(wb)).save(outPath);
if(previewDir){
 await fs.mkdir(previewDir,{recursive:true});
 for(const [sheetName,range,file] of [['作者与已读文章',`A1:F${last}`,'watchlist-preview.png'],['作者资料','A1:F9','watchlist-details.png']]){
  const img=await wb.render({sheetName,range,scale:1.25,format:'png'});await fs.writeFile(path.join(previewDir,file),new Uint8Array(await img.arrayBuffer()));
 }
 await fs.writeFile(path.join(previewDir,'watchlist-validation.json'),JSON.stringify({authors:n,counts:stats.map((s,i)=>({name:s.author.name,userRead:counts[i][0],titles:s.read.map(p=>p.title)}))},null,2));
}
console.log(JSON.stringify({output:outPath,authors:n,confirmedReadArticles:new Set(stats.flatMap(s=>s.read.map(p=>p.id))).size}));
