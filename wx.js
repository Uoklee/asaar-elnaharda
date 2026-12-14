(function(){
var D=document,LS=window.localStorage,TTL=600000;
var DAYS=['الأحد','الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت'];
var WC={0:'صافي',1:'صافي غالباً',2:'غائم جزئياً',3:'غائم',45:'شبورة',48:'شبورة',51:'رذاذ خفيف',53:'رذاذ',55:'رذاذ كثيف',61:'مطر خفيف',63:'مطر',65:'مطر غزير',71:'ثلج خفيف',73:'ثلج',75:'ثلج كثيف',80:'زخات مطر خفيفة',81:'زخات مطر',82:'زخات مطر غزيرة',95:'عواصف رعدية',96:'عواصف رعدية وبرد',99:'عواصف رعدية وبرد'};
var HH=function(d){return d.toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit',timeZone:'Africa/Cairo'})};
var fmt=function(v){return (v===null||v===undefined||isNaN(v))?'-':Math.round(v)+'°'};
var q=function(o){return Object.keys(o).map(function(k){return k+'='+encodeURIComponent(o[k])}).join('&')};
function note(txt,cls){
 var e=D.getElementById('wx-note');
 if(!e){
  var a=D.getElementById('wx-week')||D.getElementById('wx-govs')||D.getElementById('wx-day')||D.getElementById('wx-card');
  if(!a)return;
  e=D.createElement('p');e.id='wx-note';
  a.parentNode.insertBefore(e,a.nextSibling);
 }
 e.className='sub'+(cls?' '+cls:'');e.textContent=txt;
}
function weekRows(d,st){
 var out='';
 for(var i=0;i<d.time.length;i++){
  var dt=new Date(d.time[i]+'T00:00:00');
  var p=d.precipitation_probability_max?d.precipitation_probability_max[i]:null;
  out+='<tr><td>'+DAYS[dt.getDay()]+' '+d.time[i]+'</td><td>'+fmt(d.temperature_2m_max[i])+'</td><td>'+fmt(d.temperature_2m_min[i])+'</td>'+(st?'<td>'+(WC[d.weather_code[i]]||'غير متاح')+'</td>':'')+'<td>'+(p===null||p===undefined?'-':Math.round(p)+'%')+'</td></tr>';
 }
 return out;
}
function govRows(coord,data){
 var out='';
 for(var i=0;i<coord.length;i++){
  var d=data[i].daily;
  out+='<tr><td>'+coord[i][0]+'</td><td>'+fmt(d.temperature_2m_max[0])+'</td><td>'+fmt(d.temperature_2m_min[0])+'</td><td>'+(WC[d.weather_code[0]]||'غير متاح')+'</td></tr>';
 }
 return out;
}
function paint(mode,data,coord,when){
 if(mode==='govs'){
  var g=D.getElementById('wx-govs');
  if(g)g.innerHTML='<tr><th>المحافظة</th><th>العظمى</th><th>الصغرى</th><th>الحالة</th></tr>'+govRows(coord,data);
 }else if(mode==='week'){
  var t=D.getElementById('wx-week'),st=t&&t.getAttribute('data-shape')==='w';
  if(t)t.innerHTML='<tr><th>اليوم</th><th>العظمى</th><th>الصغرى</th>'+(st?'<th>الحالة</th>':'')+'<th>احتمال المطر</th></tr>'+weekRows(data,st);
  var dd=D.getElementById('wx-day');
  if(dd)dd.textContent='العظمى '+fmt(data.temperature_2m_max[0])+' والصغرى '+fmt(data.temperature_2m_min[0])+' مئوية'+(st?'، والجو '+(WC[data.weather_code[0]]||'غير متاح'):'')+'.';
 }else if(mode==='card'){
  var c=D.getElementById('wx-card');
  if(c)c.textContent=fmt(data.temperature_2m_max[0])+' / '+fmt(data.temperature_2m_min[0]);
 }
 note('الطقس محدّث من المتصفح: '+HH(when)+' (توقيت القاهرة)','wx-ok');
}
function run(url){
 var g=D.getElementById('wx-govs'),w=D.getElementById('wx-week'),dd=D.getElementById('wx-day'),c=D.getElementById('wx-card');
 var mode=g?'govs':(w?'week':(dd?'day':(c?'card':null)));
 if(!mode)return;
 var el=g||w||dd||c,coord=null,key=null,u=null;
 if(mode==='govs'){
  try{coord=JSON.parse(el.getAttribute('data-coords'))}catch(e){return}
  key='wx:govs';
  u=url||('https://api.open-meteo.com/v1/forecast?'+q({latitude:coord.map(function(x){return x[1]}).join(','),longitude:coord.map(function(x){return x[2]}).join(','),daily:'temperature_2m_max,temperature_2m_min,weather_code',timezone:'Africa/Cairo',forecast_days:'1'}));
 }else{
  var lat=el.getAttribute('data-lat'),lon=el.getAttribute('data-lon');
  if(!lat||!lon)return;
  key='wx:'+lat+','+lon;
  u=url||('https://api.open-meteo.com/v1/forecast?'+q({latitude:lat,longitude:lon,daily:'temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code',timezone:'Africa/Cairo',forecast_days:'7'}));
 }
 var cached=null;
 try{cached=JSON.parse(LS.getItem(key)||'null')}catch(e){}
 if(cached&&cached.t&&(Date.now()-cached.t)<TTL&&!url){paint(mode,cached.d,coord,new Date(cached.t));return}
 fetch(u).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(d){
  var payload=(mode==='govs')?d:(d&&d.daily);
  if(!payload)throw 0;
  if(mode==='govs'&&!Array.isArray(payload))throw 0;
  if(mode!=='govs'&&!payload.time)throw 0;
  try{LS.setItem(key,JSON.stringify({t:Date.now(),d:payload}))}catch(e){}
  paint(mode,payload,coord,new Date());
 }).catch(function(){
  var noServer=el.textContent.includes('مش متاح دلوقتي')||c&&c.textContent.trim()==='غير متاح'||dd&&dd.textContent.includes('مش متاح دلوقتي')||g&&g.rows.length<=1;
  note(noServer?'الطقس مش متاح دلوقتي من المصدر.':'تعذّر تحديث الطقس من المتصفح. الأرقام اللي فوق من آخر تحديث للسيرفر.','wx-old');
 });
}
window.wxRun=run;
run(null);
})();
