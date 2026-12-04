(function(){
if(!document.querySelector('[data-live],#lv-gold,#lv-usd'))return;
var F=function(x,d){return Number(x).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d})};
var nm=function(s){return s.sellerAr||s.seller};
var E=function(t){return String(t).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
var ok=function(x){return typeof x==='number'&&isFinite(x)&&x>0};
var T=function(a,h1){
 var r=(a.sellers||[]).filter(function(s){return ok(s.buy)&&ok(s.sell)});
 if(!r.length)throw 0;
 return '<table><tr><th>'+h1+'</th><th>\u0634\u0631\u0627\u0621 \u0645\u0646\u0643</th><th>\u0628\u064a\u0639 \u0644\u0643</th></tr>'+r.map(function(s){return '<tr><td>'+E(nm(s))+'</td><td>'+F(s.buy,2)+'</td><td>'+F(s.sell,2)+'</td></tr>'}).join('')+'</table>';
};
fetch('https://getdaleelak.com/api/v1/feed.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(f){
 var A={};f.assets.forEach(function(a){A[a.id]=a});
 var jobs=[];
 var set=function(id,html){jobs.push(function(){var e=document.getElementById(id);if(e)e.innerHTML=html})};
 var g=A['GOLD21K-EGP'],u=A['USD-EGP'];
 if(document.getElementById('lv-gold')||document.getElementById('lv-gold-p')){
  var gs=g.sellers.filter(function(s){return ok(s.sell)}),gl=gs.map(function(s){return s.sell}).sort(function(a,b){return a-b});
  if(!gl.length||!ok(g.global.value))throw 0;
  var gold=gl[Math.floor(gl.length/2)],lo=gl[0],hi=gl[gl.length-1];
  set('lv-gold',F(gold,0)+' \u062c\u0646\u064a\u0647');
  set('lv-gold-sub','\u0644\u0644\u062c\u0631\u0627\u0645\u060c \u0633\u0639\u0631 \u0627\u0644\u0628\u064a\u0639 \u0639\u0646\u062f '+gs.length+' \u0645\u062d\u0644\u0627\u062a\u060c \u0645\u0646 '+F(lo,0)+' \u0625\u0644\u0649 '+F(hi,0)+'. \u0627\u0644\u0633\u0639\u0631 \u0627\u0644\u0639\u0627\u0644\u0645\u064a \u0627\u0644\u0645\u062d\u0633\u0648\u0628 '+F(g.global.value,0)+'.');
  set('lv-gold-p','\u0639\u064a\u0627\u0631 21 \u064a\u062a\u0631\u0627\u0648\u062d \u0628\u064a\u0646 '+F(lo,0)+' \u0648'+F(hi,0)+' \u062c\u0646\u064a\u0647 \u0644\u0644\u062c\u0631\u0627\u0645 (\u0633\u0639\u0631 \u0627\u0644\u0628\u064a\u0639 \u0644\u0644\u0645\u0634\u062a\u0631\u064a). \u0627\u0644\u0633\u0639\u0631 \u0627\u0644\u0639\u0627\u0644\u0645\u064a \u0645\u062d\u0633\u0648\u0628\u0627\u064b \u0628\u0627\u0644\u062c\u0646\u064a\u0647: '+F(g.global.value,0)+' \u062c\u0646\u064a\u0647 \u0644\u0644\u062c\u0631\u0627\u0645. \u0627\u0644\u0641\u0631\u0642 \u0628\u064a\u0646 \u0627\u0644\u0633\u0639\u0631\u064a\u0646 \u0631\u0627\u062c\u0639 \u0644\u0644\u0645\u0635\u0646\u0639\u064a\u0629 \u0648\u0647\u0627\u0645\u0634 \u0627\u0644\u0645\u062d\u0644\u0627\u062a.');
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
 document.querySelectorAll('[data-live]').forEach(function(el){
  var a=A[el.getAttribute('data-asset')||'USD-EGP'];
  if(!a)throw 0;
  var h=T(a,el.getAttribute('data-live')==='ut'?'\u0627\u0644\u0628\u0646\u0643':'\u0627\u0644\u0645\u062d\u0644');jobs.push(function(){el.innerHTML=h});
 });
 var d=new Date(f.generatedAt);
 if(!isNaN(d)){
  var t=d.toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit',timeZone:'Africa/Cairo'});
  jobs.push(function(){var e=document.getElementById('lv-time');if(e)e.textContent='\u0627\u0644\u0623\u0633\u0639\u0627\u0631 \u062f\u064a \u0645\u062d\u062f\u062b\u0629 \u0645\u0646 \u062f\u0644\u064a\u0644\u0643 \u0627\u0644\u0633\u0627\u0639\u0629 '+t+' (\u062a\u0648\u0642\u064a\u062a \u0627\u0644\u0642\u0627\u0647\u0631\u0629)'});
 }
 jobs.forEach(function(j){j()});
}).catch(function(){});
})();
