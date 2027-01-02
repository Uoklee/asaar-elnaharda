(function(){
var F=function(x,d){return Number(x).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d})};
var nm=function(s){return s.sellerAr||s.seller};
var E=function(t){return String(t).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
var ok=function(x){return typeof x==='number'&&isFinite(x)&&x>0};
var M=function(a,k){var l=((a&&a.sellers)||[]).filter(function(s){return ok(s[k])}).map(function(s){return s[k]}).sort(function(x,y){return x-y});return l.length?l[Math.floor(l.length/2)]:null};
var calc=function(){
 var c=document.getElementById('calc');if(!c)return;
 var g=parseFloat(document.getElementById('calc-g').value),k=document.getElementById('calc-k').value;
 var s=parseFloat(c.getAttribute('data-s'+k)),b=parseFloat(c.getAttribute('data-b'+k));
 var ok2=isFinite(g)&&g>=0&&isFinite(s)&&isFinite(b);
 document.getElementById('calc-buy').textContent=ok2?F(g*s,0):'-';
 document.getElementById('calc-sell').textContent=ok2?F(g*b,0):'-';
};
if(document.getElementById('calc')){['calc-g','calc-k'].forEach(function(i){var e=document.getElementById(i);e.addEventListener('input',calc);e.addEventListener('change',calc)});calc()}
var AR=function(s){return s};
var AR_M=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'];
var HH=function(d){return d.toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit',timeZone:'Africa/Cairo'})};
var DD=function(d){return d.toLocaleDateString('en-GB',{day:'numeric',month:'numeric',timeZone:'Africa/Cairo'})};
var fmtTS=function(d){var h24=+d.toLocaleString('en-GB',{hour:'2-digit',hour12:false,timeZone:'Africa/Cairo'});var mi=d.toLocaleString('en-GB',{minute:'2-digit',timeZone:'Africa/Cairo'});var dd=+d.toLocaleString('en-GB',{day:'numeric',timeZone:'Africa/Cairo'});var mm=+d.toLocaleString('en-GB',{month:'numeric',timeZone:'Africa/Cairo'});return (h24%12||12)+':'+mi+' '+(h24<12?'صباحاً':'مساءً')+'، '+dd+' '+AR_M[mm-1]};
var OBS={};
var stat=function(iso,live,bad,src){
 var e=document.getElementById('lv-stat');if(!e)return;
 var d=new Date(iso||e.getAttribute('data-gen'));if(isNaN(d))return;
 var age=(Date.now()-d.getTime())/36e5,old=bad||age>6||!live;
 var when=fmtTS(d);
 var ts=document.querySelectorAll('.ts[data-live-ts]');for(var i=0;i<ts.length;i++)ts[i].parentNode.removeChild(ts[i]);
 var lab='آخر تحديث للأسعار: '+when+' بتوقيت القاهرة، وهو أقدم سعر في الصفحة. أسعار المصدر بتتجاب من السيرفر كل ما الصفحة تفتح'+(src==='browser'?'. والأرقام دي اتأكدت من المتصفح.':'.');
 var tx=old?'<b>آخر سعر متاح</b>: '+when+' بتوقيت القاهرة، وهو أقدم سعر في الصفحة. '+(live?'البيانات قديمة نسبياً وممكن تكون اتغيرت.':'ومقدرناش نجيب التحديث الحي دلوقتي.'):lab;
 e.className='stat'+(old?' old':'');e.innerHTML=tx;
 var sel=['#lv-gold','#lv-usd','[data-live]','#calc','#lv-l1'].join(',');
 var els=document.querySelectorAll(sel);
 for(var k=0;k<els.length;k++){var e=els[k];var ai=e.getAttribute('data-asset')||({'lv-gold':'GOLD21K-EGP','lv-usd':'USD-EGP','lv-gold-p':'GOLD21K-EGP','lv-usd-p':'USD-EGP','calc':'GOLD21K-EGP'}[e.id]||null);var w=null,per=false;if(ai&&OBS[ai]&&OBS[ai].observedAt&&!old){var od=new Date(OBS[ai].observedAt);if(!isNaN(od)){w=fmtTS(od);per=true}}if(!per&&e.getAttribute('data-src')){w=e.getAttribute('data-src');per=true}var nx=e.nextElementSibling,ex=(nx&&nx.tagName==='SMALL'&&/(^|\s)ts(\s|$)/.test(nx.className))?nx:null;if(!per&&ex)continue;if(!per)w=when;var txt=(old?'آخر سعر متاح من ':'آخر تحديث')+(per?' للمصدر: ':' ')+w;if(ex){ex.textContent=txt;ex.className='ts'+(old?' old':'');ex.setAttribute('data-live-ts','1')}else{var s=document.createElement('small');s.className='ts'+(old?' old':'');s.setAttribute('data-live-ts','1');s.textContent=txt;e.parentNode.insertBefore(s,e.nextSibling)}}
};
var sd=document.getElementById('lv-stat');if(sd){stat(null,true,sd.getAttribute('data-stale')==='1');sd.insertAdjacentText('beforeend',' بنراجع آخر أسعار المصدر دلوقتي…');}
if(!document.querySelector('[data-live],#lv-gold,#lv-usd,#lv-l1,#calc'))return;
var T=function(a,h1){
 var r=(a.sellers||[]).filter(function(s){return ok(s.buy)&&ok(s.sell)});
 if(!r.length)throw 0;
 return '<table><tr><th>'+h1+'</th><th>\u0634\u0631\u0627\u0621 \u0645\u0646\u0643</th><th>\u0628\u064a\u0639 \u0644\u0643</th></tr>'+r.map(function(s){return '<tr><td>'+E(nm(s))+'</td><td>'+F(s.buy,2)+'</td><td>'+F(s.sell,2)+'</td></tr>'}).join('')+'</table>';
};
var priceOptions={cache:'no-store'};
if(typeof AbortSignal!=='undefined'&&AbortSignal.timeout)priceOptions.signal=AbortSignal.timeout(10000);
fetch('https://getdaleelak.com/api/v1/feed.json',priceOptions).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(f){
 var A={};f.assets.forEach(function(a){A[a.id]=a});
 var observations=['GOLD21K-EGP','USD-EGP'].map(function(k){return Date.parse(A[k]&&A[k].observedAt)});
 if(observations.some(function(t){return !Number.isFinite(t)||t>Date.now()+300000}))throw new Error('Invalid price timestamps');
 var observed=Math.min.apply(null,observations), serverObserved=sd?Date.parse(sd.getAttribute('data-gen')):NaN;
 if(Number.isFinite(serverObserved)&&observed<serverObserved)throw new Error('Source returned an older snapshot');
 var jobs=[];
 var set=function(id,html){jobs.push(function(){var e=document.getElementById(id);if(e)e.innerHTML=html})};
 OBS=A;var g=A['GOLD21K-EGP'],u=A['USD-EGP'];
 if(document.getElementById('calc')){
  var cc=[['24','GOLD24K-EGP'],['21','GOLD21K-EGP'],['18','GOLD18K-EGP']],tmp=[];
  cc.forEach(function(x){var s=M(A[x[1]],'sell'),b=M(A[x[1]],'buy');if(!ok(s)||!ok(b))throw 0;tmp.push([x[0],s,b])});
  jobs.push(function(){var c=document.getElementById('calc');tmp.forEach(function(t){c.setAttribute('data-s'+t[0],t[1]);c.setAttribute('data-b'+t[0],t[2])});calc()});
 }
 if(document.getElementById('lv-spread')){
  var sp=M(g,'sell')-M(g,'buy'),pd=M(A['GOLDPOUND-EGP'],'sell');
  if(!ok(sp)||!ok(pd))throw 0;
  set('lv-spread',F(sp,0));set('lv-pound',F(pd,0));
 }
 if(document.getElementById('lv-gold')||document.getElementById('lv-gold-p')){
  var gs=g.sellers.filter(function(s){return ok(s.sell)}),gl=gs.map(function(s){return s.sell}).sort(function(a,b){return a-b});
  if(!gl.length||!ok(g.global.value))throw 0;
  var gold=Math.round((gl[0]+gl[gl.length-1])/2),lo=gl[0],hi=gl[gl.length-1];
  set('lv-gold',F(gold,0)+' جنيه');
  set('lv-gold-sub','منتصف المدى عند '+gs.length+' محلات صاغة: من '+F(lo,0)+' إلى '+F(hi,0)+' للجرام، والرقم ده هو منتصف المدى. أسعار محلات مش السعر الرسمي. السعر العالمي المحسوب '+F(g.global.value,0)+'.');
  set('lv-gold-p','الرقم اللي فوق هو منتصف المدى بين أقل وأعلى سعر بيع عند '+gs.length+' محلات صاغة، والأرقام اللي بتتنشر في الأخبار سعر مرجعي منفصل، فممكن يختلفوا في الوقت أو في المرجع.');
 }
 if(document.getElementById('lv-usd')||document.getElementById('lv-usd-p')){
  var nbe=u.sellers.filter(function(s){return /NBE/.test(s.seller)&&ok(s.sell)});
  var us=u.sellers.filter(function(s){return ok(s.sell)}).map(function(s){return s.sell});
  if(!us.length||!ok(u.global.value))throw 0;
  var usd=nbe.length?nbe[0].sell:u.directions.sell.best.value;
  var mn=Math.min.apply(null,us),mx=Math.max.apply(null,us);
  set('lv-usd',F(usd,2)+' \u062c\u0646\u064a\u0647');
  set('lv-usd-sub','\u0633\u0639\u0631 \u0627\u0644\u0628\u064a\u0639 \u0641\u064a \u0627\u0644\u0628\u0646\u0643 \u0627\u0644\u0623\u0647\u0644\u064a \u0627\u0644\u0645\u0635\u0631\u064a. \u0641\u064a \u0627\u0644\u0628\u0646\u0648\u0643 \u0645\u0646 '+F(mn,2)+' \u0625\u0644\u0649 '+F(mx,2)+'.');
  set('lv-usd-p','\u0633\u0639\u0631 \u0627\u0644\u0628\u064a\u0639 \u0641\u064a \u0627\u0644\u0628\u0646\u0643 \u0627\u0644\u0623\u0647\u0644\u064a \u0627\u0644\u0645\u0635\u0631\u064a '+F(usd,2)+' \u062c\u0646\u064a\u0647. \u0641\u064a \u0627\u0644\u0628\u0646\u0648\u0643 \u0627\u0644\u0623\u062e\u0631\u0649 \u0645\u0646 '+F(mn,2)+' \u0625\u0644\u0649 '+F(mx,2)+' \u062c\u0646\u064a\u0647. \u0627\u0644\u0633\u0639\u0631 \u0627\u0644\u0639\u0627\u0644\u0645\u064a '+F(u.global.value,2)+' \u062c\u0646\u064a\u0647.');
 }
 var pick=function(a){
  var S=a.sellers||[],c=S.filter(function(s){return ok(s.buy)&&ok(s.sell)});
  if(c.length){c=c.slice().sort(function(x,y){return x.sell-y.sell});return c[Math.floor(c.length/2)]}
  var se=S.filter(function(s){return ok(s.sell)}).map(function(s){return s.sell}).sort(function(x,y){return x-y});
  var bu=S.filter(function(s){return ok(s.buy)}).map(function(s){return s.buy}).sort(function(x,y){return x-y});
  if(!S.length&&a.series&&a.series.length){var z=a.series[a.series.length-1];return{sell:z.sellLo,buy:z.buyLo,seller:'\u0633\u0639\u0631 \u0627\u0644\u0633\u0648\u0642 \u0627\u0644\u0645\u0631\u062c\u0639\u064a'}}
  if(se.length&&bu.length)return{sell:se[Math.floor(se.length/2)],buy:bu[Math.floor(bu.length/2)],seller:'\u0645\u062a\u0648\u0633\u0637 \u0627\u0644\u0645\u062d\u0644\u0627\u062a'};
 };
 var PT=function(el,h1){
  var map=JSON.parse(el.getAttribute('data-map')),rows='';
  var isCur=(el.getAttribute('data-live')==='cur');
  map.forEach(function(m){var a=A[m[0]];if(!a)return;
    if(isCur){var bu=[],se=[];(a.sellers||[]).forEach(function(s){if(ok(s.buy))bu.push(s.buy);if(ok(s.sell))se.push(s.sell)});
      if(!bu.length||!se.length)throw 0;bu.sort(function(x,y){return x-y});se.sort(function(x,y){return x-y});
      var mb=(bu[0]+bu[bu.length-1])/2,ms=(se[0]+se[se.length-1])/2;
      rows+='<tr><td>'+E(m[1])+'</td><td>'+F(mb,2)+'</td><td>'+F(ms,2)+'</td><td>'+E('منتصف مدى '+se.length+' بنك')+'</td></tr>';return;}
    var b=pick(a);if(b){if(!ok(b.buy)||!ok(b.sell))throw 0;rows+='<tr><td>'+E(m[1])+'</td><td>'+F(b.buy,2)+'</td><td>'+F(b.sell,2)+'</td><td>'+E(nm(b))+'</td></tr>'}});
  if(!rows)throw 0;
  return '<table><tr><th>'+h1+'</th><th>\u0634\u0631\u0627\u0621 \u0645\u0646\u0643</th><th>\u0628\u064a\u0639 \u0644\u0643</th><th>\u0639\u0646\u062f</th></tr>'+rows+'</table>';
 };
 var PH=function(name,a,unit,dec,back,when){
  var sr=a.series;if(!sr||sr.length<back+1)throw 0;
  var t=sr[sr.length-1].sellLo,p=sr[sr.length-1-back].sellLo;
  if(!ok(t)||!ok(p))throw 0;
  var d=t-p,pc=d/p*100,mv;
  if(Math.abs(pc)<0.05)mv='\u062b\u0627\u0628\u062a \u062a\u0642\u0631\u064a\u0628\u0627\u064b';
  else mv=(d>0?'\u0627\u0631\u062a\u0641\u0639':'\u0646\u0632\u0644')+' '+F(Math.abs(d),dec)+' '+unit+' ('+Math.abs(pc).toFixed(1)+'%)';
  return '<li><b>'+name+'</b>: \u0623\u0642\u0644 \u0633\u0639\u0631 \u0628\u064a\u0639 \u0627\u0644\u0646\u0647\u0627\u0631\u062f\u0629 '+F(t,dec)+' '+unit+'\u060c \u0645\u0642\u0627\u0628\u0644 '+F(p,dec)+' '+when+'\u060c \u064a\u0639\u0646\u064a '+mv+'.</li>';
 };
 if(document.getElementById('lv-l1')){
  var s925=A['SILVER925-EGP'];
  if(!g||!u||!s925)throw 0;
  var gU='\u062c\u0646\u064a\u0647 \u0644\u0644\u062c\u0631\u0627\u0645',bk=Math.min(7,g.series.length-1);
  var N1='\u0627\u0644\u0630\u0647\u0628 \u0639\u064a\u0627\u0631 21',N2='\u0627\u0644\u062f\u0648\u0644\u0627\u0631',N3='\u0627\u0644\u0641\u0636\u0629 \u0639\u064a\u0627\u0631 925',JN='\u062c\u0646\u064a\u0647';
  var a1=PH(N1,g,gU,0,1,'\u0625\u0645\u0628\u0627\u0631\u062d')+PH(N2,u,JN,2,1,'\u0625\u0645\u0628\u0627\u0631\u062d')+PH(N3,s925,gU,2,1,'\u0625\u0645\u0628\u0627\u0631\u062d');
  var a7=PH(N1,g,gU,0,bk,'\u0645\u0646 \u0623\u0633\u0628\u0648\u0639')+PH(N2,u,JN,2,bk,'\u0645\u0646 \u0623\u0633\u0628\u0648\u0639')+PH(N3,s925,gU,2,bk,'\u0645\u0646 \u0623\u0633\u0628\u0648\u0639');
  set('lv-l1',a1);set('lv-l7',a7);
 }
 document.querySelectorAll('[data-live]').forEach(function(el){
  var kd=el.getAttribute('data-live');
  if(kd==='cur'||kd==='sv'){var hh=PT(el,kd==='cur'?'\u0627\u0644\u0639\u0645\u0644\u0629':'\u0627\u0644\u0639\u064a\u0627\u0631');jobs.push(function(){el.innerHTML=hh});return}
  var a=A[el.getAttribute('data-asset')||'USD-EGP'];
  if(!a)throw 0;
  var h=T(a,el.getAttribute('data-live')==='ut'?'\u0627\u0644\u0628\u0646\u0643':'\u0627\u0644\u0645\u062d\u0644');jobs.push(function(){el.innerHTML=h});
 });
 var fs=[g,u].some(function(a){return a.freshness&&a.freshness.stale===true});
 jobs.push(function(){stat(new Date(observed).toISOString(),true,fs,'browser')});
 jobs.forEach(function(j){j()});
}).catch(function(){stat(null,false,false)});
})();
