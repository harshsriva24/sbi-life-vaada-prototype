/* =====================================================================
   Vaada · SBI Life SmartCare concept prototype
   Everything below runs in the browser. No server, no API, no real data.
   Structure: 1 icons · 2 state + maths · 3 helpers · 4 screens · 5 actions · 6 demo guide
   ===================================================================== */

/* ---------- 1. ICONS (inline SVG, outline style like the current app) ---------- */
const P = {
  home:'<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/>',
  policy:'<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h7M9 17h5"/><circle cx="17.5" cy="17.5" r="3.2" class="acc"/>',
  pay:'<rect x="3" y="6" width="18" height="12" rx="2"/><circle cx="12" cy="12" r="2.6" class="acc"/><path d="M6 9v.01M18 15v.01"/>',
  user:'<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
  menu:'<path d="M4 7h16M4 12h16M4 17h16"/>',
  search:'<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>',
  bell:'<path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 21a2 2 0 0 0 4 0"/>',
  back:'<path d="M15 5l-7 7 7 7"/>', right:'<path d="M9 5l7 7-7 7"/>', x:'<path d="M6 6l12 12M18 6L6 18"/>',
  check:'<path d="M5 12l4 4 10-10"/>',
  shield:'<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
  heartHand:'<path d="M12 12s-4-2.4-4-5.2A2.3 2.3 0 0 1 12 5.5a2.3 2.3 0 0 1 4 1.3C16 9.6 12 12 12 12z"/><path d="M3 16l4-1 5 1.5 4.5-1.5a1.5 1.5 0 0 1 1 2.8L12 20l-5 .5L3 19z"/>',
  autodebit:'<path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v4h-4"/><path d="M12 8v4l3 2"/>',
  revival:'<path d="M4 12a8 8 0 0 1 14-5l2-2v6h-6l2.2-2.2A5.5 5.5 0 0 0 6.5 12"/><circle cx="12" cy="15.5" r="2.2" class="acc"/>',
  profile:'<rect x="4" y="3" width="16" height="18" rx="2"/><circle cx="12" cy="10" r="2.6"/><path d="M8 17c.8-2 2.2-3 4-3s3.2 1 4 3" class="acc"/>',
  cert:'<path d="M6 3h12v14l-6 4-6-4z"/><path d="M9 9l2 2 4-4" class="acc"/>',
  govt:'<path d="M3 20h18M5 20V10M9 20V10M15 20V10M19 20V10M3 10l9-6 9 6z"/>',
  bank:'<path d="M3 21h18M5 21V10l7-5 7 5v11M10 21v-6h4v6"/>',
  swarna:'<circle cx="12" cy="9" r="4.5"/><path d="M8.5 13l-1.5 8 5-2.5 5 2.5-1.5-8" class="acc"/>',
  fund:'<path d="M4 20V8M10 20V4M16 20v-9M22 20H2"/><path d="M4 8l6-4 6 7" class="acc"/>',
  freq:'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/><path d="M9 15h6" class="acc"/>',
  loan:'<path d="M6 3h9l4 4v14H6z"/><path d="M12 11v6M10 13c0-1.5 4-1.5 4 0s-4 1.5-4 3 4 1.5 4 0" class="acc"/>',
  history:'<path d="M12 8v4l3 2"/><path d="M4 12a8 8 0 1 0 2.3-5.6L4 8"/><path d="M4 3v5h5" class="acc"/>',
  receipt:'<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6" class="acc"/>',
  pan:'<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="11" r="2"/><path d="M13 10h5M13 13h4M6 16c.7-1.4 1.7-2 3-2s2.3.6 3 2" class="acc"/>',
  buy:'<path d="M5 8h14l-1 12H6z"/><path d="M9 8a3 3 0 0 1 6 0" class="acc"/>',
  calc:'<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8 12h2M12 12h2M8 16h2M12 16h2M16 12v4" class="acc"/>',
  online:'<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/><path d="M7 10l3 2 4-4" class="acc"/>',
  book:'<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M8 7h7M8 11h5" class="acc"/>',
  link:'<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7L12 6.3"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7L12 17.7" class="acc"/>',
  pin:'<path d="M12 21s-7-6.5-7-12a7 7 0 0 1 14 0c0 5.5-7 12-7 12z"/><circle cx="12" cy="9" r="2.5" class="acc"/>',
  phone:'<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
  chat:'<path d="M4 20l1.5-4A8 8 0 1 1 9 19.5z"/><path d="M9 10h6M9 13h4" class="acc"/>',
  family:'<circle cx="7" cy="7" r="2.6"/><circle cx="17" cy="7" r="2.6"/><path d="M2.5 20v-4a4.5 4.5 0 0 1 9 0v4M12.5 20v-4a4.5 4.5 0 0 1 9 0v4"/><circle cx="12" cy="13.2" r="1.7" class="acc"/>',
  heart:'<path d="M12 20s-8-4.5-8-11a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 9c0 6.5-8 11-8 11z"/>',
  key:'<circle cx="7.5" cy="15.5" r="3.7"/><path d="M10.2 12.8L19 4M15.5 7.5l2.5 2.5M13 10l2 2" class="acc"/>',
  seed:'<path d="M12 21v-9"/><path d="M12 12c0-4-3-6-7-6 0 4 3 6 7 6zM12 14c0-3 2.5-5 6-5 0 3-2.5 5-6 5z" class="acc"/>',
  growth:'<path d="M3 20h18"/><path d="M5 16l4-4 3 3 6-7" /><path d="M15 8h3v3" class="acc"/>',
  lock:'<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/><circle cx="12" cy="16" r="1.3" class="acc"/>',
  eye:'<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3" class="acc"/>',
  sparkle:'<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8z" class="acc"/>',
  mic:'<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',
  refresh:'<path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v4h-4"/>',
  cal:'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
  user2:'<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
  share:'<circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="6" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="M8.2 11l7.6-4M8.2 13l7.6 4"/>',
  info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/>',
  trash:'<path d="M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14"/>',
  download:'<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
  globe:'<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>',
  send:'<path d="M4 12l16-8-6 16-2-7z"/>',
  moon:'<path d="M20 14A8 8 0 1 1 10 4a6.5 6.5 0 0 0 10 10z"/>',
  star:'<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>'
};
const ic=(n,s=22,sw=1.7)=>`<svg class="ic" width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${(P[n]||P.info).replace(/class="acc"/g,'stroke="#b3205e"')}</svg>`;

/* SBI Life wordmark, redrawn for this concept (blue keyhole disc + name). Swap in the official logo file if you have one. */
const keyhole = h=>`<svg width="${h}" height="${h}" viewBox="0 0 24 24"><circle cx="12" cy="12" r="11" fill="#2A9AD6"/><circle cx="12" cy="9.6" r="3.1" fill="#fff"/><path d="M10.6 11.8h2.8l.8 6.2h-4.4z" fill="#fff"/></svg>`;
const logo=(h=22,sc=true)=>`<span class="sbilogo" style="font-size:${h}px">${keyhole(h)}<span class="s">SBI</span><span class="l">Life</span>${sc?`<span class="sc" style="font-size:${h*.95}px">Smart<b>Care</b></span>`:''}</span>`;

/* ---------- 2. STATE + MATHS ---------- */
const LAKH=100000, CRORE=10000000;
const fresh=()=>({
  lang:(localStorage.getItem('vaada_lang')||'en'),
  screen:'login', stack:[], logged:false, tab:'transact', svc:'less',
  user:{name:'Arjun', full:'Arjun Mehta', age:24, salary:42000, city:'Pune', mobile:'98765 43210', dob:'14/08/2002'},
  promises:[
    {id:'parents', ic:'family', on:true,  kind:'monthly', amt:15000,  yrs:20, min:5000, max:40000, step:1000},
    {id:'sister',  ic:'book',   on:true,  kind:'monthly', amt:5000,   yrs:4,  min:2000, max:20000, step:500},
    {id:'loan',    ic:'loan',   on:true,  kind:'lump',    amt:380000, min:100000, max:1500000, step:10000},
    {id:'future',  ic:'heart',  on:false, kind:'monthly', amt:20000,  yrs:15, min:10000, max:60000, step:2000},
    {id:'home',    ic:'home',   on:false, kind:'lump',    amt:2500000,min:1000000,max:5000000, step:100000, hidden:true}
  ],
  mapSeen:false, startOpt:'floor', planType:'fp', pay:'upi',
  health:{tobacco:'no', cond:'no', risky:'no', other:'no'}, human:'advisor',
  hasPolicy:false, policy:null, homeLoan:false,
  nominee:{rel:'maa', name:'Sunita Mehta', share:100, told:false},
  consent:{salary:false, moments:false, wa:false}, cap:2, ai:true
});
let S=fresh();

const needOf=()=>S.promises.filter(p=>p.on).reduce((a,p)=>a+(p.kind==='monthly'?p.amt*12*p.yrs:p.amt),0);
const recommended=()=>Math.max(10,Math.ceil(needOf()*1.15/LAKH/5)*5)*LAKH;       // +15% buffer for inflation, rounded up to 5 lakh
const floorCover=()=>{ const g=id=>S.promises.find(p=>p.id===id); let x=0;
  if(g('loan').on)x+=g('loan').amt;                                                 // urgent = loan + sibling + 2 years of parents' support
  if(g('sister').on)x+=g('sister').amt*12*g('sister').yrs; if(g('parents').on)x+=g('parents').amt*24;
  return Math.max(5,Math.ceil(x/LAKH/5)*5)*LAKH; };
const premium=c=>Math.round(c/LAKH*8.8*(S.planType==='fp'?1.08:1));                // illustrative: age 24, non-smoker, to age 60
const perDay=c=>Math.round(premium(c)/30.4);
const startOptions=()=>{ const r=recommended(), f=floorCover();
  return [{id:'floor',cover:Math.min(f,r)},{id:'full',cover:r},{id:'plus',cover:r+25*LAKH}]; };
const chosenCover=()=>startOptions().find(o=>o.id===S.startOpt).cover;
const protectedPct=()=>{const n=needOf(); return n? Math.min(100,Math.round((S.policy?S.policy.cover:0)/(n*1.0)*100)):0;};

/* ---------- 3. HELPERS ---------- */
const $=s=>document.querySelector(s);
const t=(k,v)=>{ let s=(STR[S.lang]&&STR[S.lang][k]); if(s==null) s=STR.en[k]; if(s==null) return k;
  if(v) for(const x in v) s=s.split('{'+x+'}').join(v[x]); return s; };
const inr=n=>'₹'+Math.round(n).toLocaleString('en-IN');
const num=n=>{ const r=Math.round(n*100)/100; return Number.isInteger(r)?String(r):String(r).replace(/\.?0+$/,''); };
const lk=n=> n>=CRORE ? '₹'+num(n/CRORE)+' '+t('crore') : '₹'+num(n/LAKH)+' '+t('lakh');
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const fdate=d=>`${d.getDate()} ${MON[d.getMonth()]} ${d.getFullYear()}`;
const nextDue=()=>{const d=new Date(); d.setMonth(d.getMonth()+1); if(S.consent.salary) d.setDate(2); return d;};   // day after salary only if the user allowed it
const pname=id=>t('p_'+id);
const save=()=>localStorage.setItem('vaada_lang',S.lang);

function appbar(){ return `<div class="appbar">
  <button class="ab-btn" data-a="drawer" aria-label="Menu">${ic('menu',20)}</button>
  ${logo(21)}
  <div class="ab-right"><button class="ab-btn" data-a="toast" data-p="soon">${ic('search',19)}</button>
  <button class="ab-btn" data-a="go" data-p="notes">${ic('bell',19)}<span class="badge">${S.hasPolicy?2:1}</span></button></div></div>`; }
function pagehead(title,back=true){ return `<div class="pagehead">${back?`<button class="bk" data-a="back" aria-label="Back">${ic('back',22,2.2)}</button>`:'<span style="width:30px"></span>'}<h1>${title}</h1></div>`; }
const tabs=[['home','home','tab_home'],['policy','policy','tab_policy'],['pay','pay','tab_pay'],['profile','user','tab_profile']];
function nav(){
  const on={home:['home','vaada','promises','start','check','done','grows','family'],policy:['policy'],pay:['pay'],profile:['profile','privacy','ai','human','notes','services']};
  $('#tabbar').innerHTML=tabs.map(([k,i,l])=>`<button class="${(on[k]||[]).includes(S.screen)?'on':''}" data-a="go" data-p="${k}" data-root="1">${ic(i,25)}<span>${t(l)}</span></button>`).join('');
}
const langChip=()=>`<div class="row" style="justify-content:flex-end;gap:6px;padding:10px 14px 0;background:#fff">
  <button class="chip ${S.lang==='en'?'on':''}" data-a="lang" data-p="en">English</button><button class="chip ${S.lang==='hi'?'on':''}" data-a="lang" data-p="hi">हिन्दी</button></div>`;
const tile=(icn,label,act,p,isNew)=>`<button class="tile" data-a="${act}" data-p="${p||''}"><span class="ib">${ic(icn,28,1.6)}</span><span>${label}${isNew?`<span class="new">${t('new')}</span>`:''}</span></button>`;
const sw=(on,act,p)=>`<button class="sw ${on?'on':''}" data-a="${act}" data-p="${p}" aria-pressed="${on}"></button>`;
const radio=(on,act,p,title,sub,right='')=>`<button class="radio ${on?'on':''}" data-a="${act}" data-p="${p}"><span class="rd"></span><span style="flex:1"><b style="color:var(--ink);font-size:14px">${title}</b>${sub?`<div class="small muted" style="margin-top:2px;line-height:1.4">${sub}</div>`:''}</span>${right}</button>`;

/* ---------- 4. SCREENS ---------- */
const SCR={};

/* LOGIN: copies the current SmartCare login (Mobile / Email / Policy, DOB, captcha, OTP) and adds the "no policy yet" door */
SCR.login=()=>`${langChip()}
  <div class="login-top">${logo(26)}</div>
  <div class="pad" style="padding-top:6px;background:#fff">
    <div class="hero" style="margin-bottom:12px"><span class="wm">${ic('heartHand',110,1.2)}</span><small>${t('welcomeTo')}</small><h2 style="margin-bottom:0">SmartCare</h2></div>
  </div>
  <div class="pad" style="padding-top:0">
    <div class="card" style="padding:0;overflow:hidden">
      <div class="tabs" style="margin:0;background:var(--lav)"><button class="on">${t('mobile')}</button><button data-a="toast" data-p="soon">${t('email')}</button><button data-a="toast" data-p="soon">${t('policyNo')}</button></div>
      <div style="padding:14px">
        <div class="field ok">${ic('phone',18)}<input value="${S.user.mobile.replace(' ','')}" inputmode="numeric" aria-label="${t('mobileLbl')}"></div>
        <div class="field ok">${ic('cal',18)}<input value="${S.user.dob}" aria-label="DOB"></div>
        <div class="captcha"><div class="cp">3 + 83 = ?</div><span class="muted">${ic('mic',20)}</span><span style="color:var(--indigo)">${ic('refresh',20)}</span></div>
        <div class="field ok"><input value="86" aria-label="captcha"></div>
        <button class="btn" data-a="otp" data-p="home">${ic('send',18)} ${t('genOtp')}</button>
      </div>
    </div>
    <div class="vcard fade">
      <div class="row" style="gap:12px"><span style="color:var(--magenta)">${ic('seed',34,1.5)}</span>
        <div style="flex:1"><div class="row" style="gap:0"><b style="font-size:15px;color:var(--ink)">${t('noPolicy')}</b><span class="new">${t('new')}</span></div>
        <div class="small muted" style="margin-top:2px">${t('noPolicySub')}</div></div></div>
      <button class="btn mag" style="margin-top:12px" data-a="otp" data-p="promises">${t('buildVaada')} ${ic('right',18,2.2)}</button>
    </div>
    <div class="promo"><div class="y25"><b>25</b><span>${t('years')}</span></div><p>${t('lifeKe')}</p><q>${t('tagline')}</q></div>
    <div class="tiny muted" style="text-align:center;padding:2px 10px 18px">${t('protoNote')}</div>
  </div>`;

SCR.otp=()=>`<div class="login-top">${logo(26)}</div>
  <div class="pad" style="background:#fff;text-align:center;padding-bottom:30px;min-height:calc(100% - 66px)">
    <h2 style="margin:14px 0 4px;color:var(--ink)">${t('otpTitle')}</h2>
    <div class="muted small">${t('otpSent')} +91 ${S.user.mobile.slice(0,5)}XXXXX</div>
    <div class="otp" id="otpbox">${[0,1,2,3,4,5].map(i=>`<div id="o${i}"></div>`).join('')}</div>
    <div class="small muted" id="otpnote">${t('otpAuto')}</div>
  </div>`;

/* HOME: existing SmartCare home (welcome card, policy card, Quick Services, tabs, Favourites) + Vaada add-on */
const QS=[['pay','Pay Premium','go','pay'],['autodebit','Set Auto Debit','go','pay'],['revival','Online Revival','toast','soon'],['profile','Profile Update','go','profile'],
  ['cert','Life Certificate','toast','soon'],['govt','PMJJBY','toast','soon'],['bank','SBI Salary Account','toast','soon'],['swarna','Swarna Ganga','toast','soon']];
const TABS={transact:[['fund','Fund Switch'],['fund','Fund Redirection'],['freq','Frequency Change'],['loan','Avail Policy Loan']],
  view:[['history','Payment History'],['fund','Fund Value'],['receipt','View Bonus'],['loan','Loan Quote']],
  track:[['policy','Track Proposal'],['loan','Track Loan'],['cert','Track Claim'],['pay','Track Premium']],
  explore:[['buy','Buy Online'],['calc','Tools & Calculators'],['book','Knowledge Center'],['pin','Locate Us']]};
const tn=x=>({'Pay Premium':'qs_pay','Set Auto Debit':'qs_auto','Online Revival':'qs_rev','Profile Update':'qs_prof','Life Certificate':'qs_cert','PMJJBY':'qs_pm','SBI Salary Account':'qs_sal','Swarna Ganga':'qs_sw',
  'Fund Switch':'t_fs','Fund Redirection':'t_fr','Frequency Change':'t_fc','Avail Policy Loan':'t_apl','Payment History':'t_ph','Fund Value':'t_fv','View Bonus':'t_vb','Loan Quote':'t_lq',
  'Track Proposal':'t_tp','Track Loan':'t_tl','Track Claim':'t_tc','Track Premium':'t_tpr','Buy Online':'t_bo','Tools & Calculators':'t_tc2','Knowledge Center':'t_kc','Locate Us':'t_lu'}[x]||x);
function vaadaCard(){
  const pr=S.promises.filter(p=>p.on), pct=protectedPct();
  const chips=pr.slice(0,3).map(p=>`<span class="pill lav">${pname(p.id)}</span>`).join(' ');
  return `<div class="vcard fade">
    <div class="row sp"><div class="row" style="gap:8px"><span style="color:var(--magenta)">${ic('seed',24)}</span><b style="font-size:16px;color:var(--ink)">Vaada</b><span class="new" style="margin:0">${t('new')}</span></div>
      <span class="pill ${pct>=100?'ok':'am'}">${S.hasPolicy?t('protectedN',{n:Math.min(pct,100)}):t('notYet')}</span></div>
    <div class="small muted" style="margin:6px 0 8px">${S.hasPolicy?t('vcHave'):t('vcNone')}</div>
    <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px">${chips}</div>
    <div class="meter ${pct>=100?'g':''}"><i style="width:${S.hasPolicy?Math.max(6,Math.min(pct,100)):0}%"></i></div>
    <div class="row sp small" style="margin:6px 0 12px"><span class="muted">${S.hasPolicy?t('covered',{a:lk(S.policy.cover)}):t('needs',{a:lk(needOf())})}</span><span class="muted">${t('needs',{a:lk(needOf())})}</span></div>
    <button class="btn mag" data-a="go" data-p="${S.hasPolicy?'vaada':(S.mapSeen?'start':'promises')}">${S.hasPolicy?t('openVaada'):(S.mapSeen?t('contStart'):t('buildMap'))} ${ic('right',18,2.2)}</button></div>`;
}
function policyCard(){
  if(!S.hasPolicy) return `<div class="card"><div class="row sp"><span class="pill lav">${t('noActive')}</span></div>
    <div class="small muted" style="margin-top:10px;line-height:1.5">${t('noPolicyHome')}</div></div>`;
  const p=S.policy;
  return `<div class="card fade"><div class="row sp"><span class="pill">${t('protection')}</span><span class="small"><i class="dot"></i> <b style="color:var(--green)">${t('inforce')}</b></span></div>
    <h4 style="text-align:center;margin:12px 0 12px;font-size:15px">SBI Life – Smart Shield Plus</h4>
    <div class="kv"><div><label>${t('policyNoL')}</label><b>${p.no}</b></div><div><label>${t('sumAssured')}</label><b>${inr(p.cover)}</b></div>
    <div><label>${t('premium')}</label><b>${inr(premium(p.cover))}</b></div><div><label>${t('payMode')}</label><b>${t('monthly')}</b></div>
    <div><label>${t('commence')}</label><b>${fdate(p.start)}</b></div><div><label>${t('payTerm')}</label><b>${p.term} ${t('yrs')}</b></div>
    <div><label>${t('maturity')}</label><b>${t('noMaturity')}</b></div><div><label>${t('dueDate')}</label><b>${fdate(nextDue())}</b></div></div>
    <button class="btn" style="margin-top:14px" data-a="go" data-p="pay">${t('autoActive')}</button></div>`;
}
SCR.home=()=>{
  const QS_html=QS.map(([i,l,a,g])=>tile(i,t(tn(l)),a,g)).join('');
  const T=TABS[S.tab].map(([i,l])=>tile(i,t(tn(l)),'toast','soon')).join('');
  return `${appbar()}<div class="pad">
    <div class="hero"><span class="wm">${ic('heartHand',120,1.2)}</span><small>${S.hasPolicy?t('welcomeBack'):t('welcomeTo')}</small>
      <h2>${S.hasPolicy?S.user.name:'SmartCare'}</h2><div class="small" style="opacity:.9">${S.hasPolicy?t('polCount',{n:1,a:1}):t('polCount',{n:0,a:0})}</div><div class="dots"><i></i><i></i></div></div>
    ${vaadaCard()}
    ${policyCard()}
    <div class="promo"><div class="y25"><b>25</b><span>${t('years')}</span></div><p>${t('lifeKe')}</p><q>${t('tagline')}</q></div>
    <div class="card"><h3 style="color:var(--magenta)">${t('quick')}</h3><div class="grid4">${QS_html}</div>
      <div style="text-align:center;margin-top:8px"><span class="link">${t('less')}</span></div>
      <div class="tabs" style="margin-top:8px">${['transact','view','track','explore'].map(k=>`<button class="${S.tab===k?'on':''}" data-a="tab" data-p="${k}">${t('tb_'+k)}</button>`).join('')}</div>
      <div class="grid4">${T}</div></div>
    <div class="card" style="padding:0;overflow:hidden"><div class="row sp" style="background:var(--grad);color:#fff;padding:11px 14px;font-weight:900"><span>${t('favs')}</span><span class="small">${t('customise')}</span></div>
      <div class="grid2" style="padding:12px">${tile('history',t('t_ph'),'toast','soon')}${tile('freq',t('t_fc'),'toast','soon')}${tile('pan',t('t_pan'),'toast','soon')}${tile('receipt',t('t_rr'),'toast','soon')}</div></div>
    <div class="tiny muted" style="text-align:center;padding:2px 10px 12px">${t('protoNote')}</div></div>`;
};

/* MY POLICY (existing screen: About / Actions / Downloads + nominee details) */
SCR.policy=()=>{ const p=S.policy;
  return `${appbar()}${pagehead(t('tab_policy'),false)}<div class="pad">${!p?`
    <div class="card" style="text-align:center;padding:28px 18px"><div style="color:var(--indigo)">${ic('policy',54,1.3)}</div><h3 style="margin-top:10px">${t('noActive')}</h3>
    <div class="small muted" style="margin-bottom:14px">${t('noPolicyHome')}</div><button class="btn mag" data-a="go" data-p="${S.mapSeen?'start':'promises'}">${t('buildVaada')}</button></div>`:`
    <div style="text-align:center;margin-bottom:12px"><span class="pill" style="background:var(--indigo);padding:7px 16px">SBI LIFE - SMART SHIELD PLUS</span></div>
    <div class="card"><div class="row sp"><h3 style="margin:0">SBI LIFE - SMART SHIELD PLUS</h3><span class="pill">${t('protection')}</span></div>
      <div class="tabs" style="margin-top:8px"><button class="on">${t('about')}</button><button data-a="toast" data-p="soon">${t('actions')}</button><button data-a="toast" data-p="soon">${t('downloads')}</button></div>
      <h4 style="color:var(--indigo);font-size:15px;margin-bottom:10px">${t('polDetails')}</h4>
      <div class="kv"><div><label>${t('holder')}</label><b>${S.user.full}</b></div><div><label>${t('policyNoL')}</label><b>${p.no}</b></div>
      <div><label>${t('status')}</label><b style="color:var(--green)">${t('inforce')}</b></div><div><label>${t('sumAssured')}</label><b>${inr(p.cover)}</b></div>
      <div><label>${t('polTerm')}</label><b>${p.term} ${t('yrs')}</b></div><div><label>${t('premTerm')}</label><b>${p.term} ${t('yrs')}</b></div>
      <div><label>${t('commence')}</label><b>${fdate(p.start)}</b></div><div><label>${t('plan')}</label><b>${t('planFP')}</b></div>
      <div><label>${t('premium')}</label><b>${inr(premium(p.cover))}</b></div><div><label>${t('payMode')}</label><b>${t('monthly')}</b></div></div></div>
    <div class="card"><h3 style="color:var(--indigo)">${t('nomDetails')}</h3>
      <div class="row sp"><div class="row"><span class="ic" style="width:40px;height:40px;border-radius:50%;background:var(--lav2);color:var(--indigo)">${ic('user',20)}</span><div><b>${S.nominee.name}</b><div class="small muted">${t('rel_maa')} · ${S.nominee.share}%</div></div></div></div>
      <button class="btn ghost" style="margin-top:12px" data-a="go" data-p="family">${ic('key',18)} ${t('famKey')} <span class="new">${t('new')}</span></button></div>`}
  </div>`; };

/* PAY PREMIUM (existing: pay + Set Auto Debit). Add-on: auto-debit day set after the salary credit */
SCR.pay=()=>{ const p=S.policy; return `${appbar()}${pagehead(t('tab_pay'),false)}<div class="pad">${!p?`
  <div class="card" style="text-align:center;padding:28px 18px"><div style="color:var(--indigo)">${ic('pay',54,1.3)}</div><h3 style="margin-top:10px">${t('nothingDue')}</h3><div class="small muted">${t('nothingDueSub')}</div></div>`:`
  <div class="card"><div class="row sp"><div><div class="small muted">SBI Life – Smart Shield Plus</div><div style="font-size:26px;font-weight:900;color:var(--ink)">${inr(premium(p.cover))}</div></div><span class="pill am">${t('due')} ${fdate(nextDue())}</span></div>
    <button class="btn" style="margin-top:12px" data-a="toast" data-p="paydemo">${t('payNow')}</button></div>
  <div class="card"><div class="row sp"><div class="row"><span style="color:var(--indigo)">${ic('autodebit',24)}</span><b>${t('autoDebit')}</b></div><span class="pill ok">${t('active')}</span></div>
    <div class="small muted" style="margin:8px 0">${t('autoSub',{m:'UPI AutoPay · SBI ••4210'})}</div>
    <div class="hr"></div><div class="row sp"><div style="flex:1"><div class="row" style="gap:0"><b style="font-size:14px">${t('salaryDay')}</b><span class="new">${t('new')}</span></div>
      <div class="small muted" style="margin-top:2px">${t('salaryDaySub')}</div></div>${sw(S.consent.salary,'cons','salary')}</div></div>`}</div>`; };

/* PROFILE (existing: personal info + bank details). Add-on rows: privacy, human help, AI explainer, language */
SCR.profile=()=>`${appbar()}${pagehead(t('tab_profile'),false)}<div class="pad">
  <div class="card"><div class="row"><span class="ic" style="width:54px;height:54px;border-radius:50%;background:var(--hero);color:#fff;font-size:22px;font-weight:900">A</span>
    <div><b style="font-size:17px;color:var(--ink)">${S.user.full}</b><div class="small muted">+91 ${S.user.mobile} · ${S.user.city}</div></div></div></div>
  <div class="card"><h3>${t('personal')}</h3><div class="kv"><div><label>${t('custId')}</label><b>31207745</b></div><div><label>DOB</label><b>${S.user.dob}</b></div>
    <div><label>${t('gender')}</label><b>${t('male')}</b></div><div><label>${t('mobileLbl')}</label><b>${S.user.mobile}</b></div></div>
    <div class="hr"></div><div class="kv"><div><label>${t('bankAcc')}</label><b>SBI ••••4210</b></div><div><label>${t('accType')}</label><b>${t('salaryAcc')}</b></div></div></div>
  <div class="sec">${t('vaadaSettings')}</div>
  <div class="card" style="padding:0">
    <button class="di" data-a="go" data-p="privacy">${ic('lock',22)}<span style="flex:1">${t('privacyTitle')}</span><span class="new">${t('new')}</span>${ic('right',18)}</button>
    <button class="di" data-a="go" data-p="human">${ic('user2',22)}<span style="flex:1">${t('talkPerson')}</span>${ic('right',18)}</button>
    <button class="di" data-a="go" data-p="ai">${ic('sparkle',22)}<span style="flex:1">${t('howAi')}</span>${ic('right',18)}</button>
    <button class="di" data-a="langsheet" style="border-bottom:0">${ic('globe',22)}<span style="flex:1">${t('language')}</span><span class="muted small">${S.lang==='en'?'English':'हिन्दी'}</span>${ic('right',18)}</button></div>
  <button class="btn ghost" data-a="reset">${t('logout')}</button><div class="tiny muted" style="text-align:center;padding:12px">${t('protoNote')}</div></div>`;

SCR.notes=()=>`${appbar()}${pagehead(t('notifs'))}<div class="pad">
  <div class="card"><div class="row" style="align-items:flex-start"><span style="color:var(--magenta)">${ic('seed',24)}</span><div><b>${t('nt1')}</b><div class="small muted" style="margin-top:3px">${t('nt1s')}</div></div></div></div>
  ${S.hasPolicy?`<div class="card"><div class="row" style="align-items:flex-start"><span style="color:var(--indigo)">${ic('autodebit',24)}</span><div><b>${t('nt2')}</b><div class="small muted" style="margin-top:3px">${t('nt2s',{d:fdate(nextDue())})}</div></div></div></div>`:''}
  <div class="note">${ic('info',18)}<span>${t('capNote',{n:S.cap})}</span></div></div>`;

/* ---- VAADA hub ---- */
SCR.vaada=()=>{ const done=[S.mapSeen,S.hasPolicy,S.homeLoan,S.nominee.told];
  const mod=[['promises','seed','m1',S.mapSeen],['start','growth','m2',S.hasPolicy],['grows','autodebit','m3',S.homeLoan],['family','key','m4',S.nominee.told]];
  return `${appbar()}${pagehead('Vaada')}<div class="pad">
  <div class="hero" style="padding:18px"><span class="wm">${ic('seed',120,1.2)}</span><small>${t('hubKicker')}</small><h2 style="font-size:22px;line-height:1.2;margin-top:4px">${t('hubTitle')}</h2><div class="small" style="opacity:.9">${t('hubSub')}</div></div>
  ${mod.map(([g,i,k,d],ix)=>`<button class="pm on" style="width:100%;text-align:left" data-a="go" data-p="${g}"><span class="ib">${ic(i,24)}</span>
    <div style="flex:1"><div class="row sp"><span class="big">${ix+1}. ${t(k)}</span>${d?`<span class="pill ok">${t('done')}</span>`:''}</div><div class="small muted" style="margin-top:3px;line-height:1.4">${t(k+'s')}</div></div></button>`).join('')}
  <div class="note">${ic('lock',18)}<span>${t('hubNote')}</span></div>
  <div style="height:10px"></div><button class="btn ghost" data-a="go" data-p="human">${ic('user2',18)} ${t('talkPerson')}</button></div>`; };

/* ---- 1. PROMISE MAP ---- */
SCR.promises=()=>{ const need=needOf(), rec=recommended(); const on=S.promises.filter(p=>p.on);
  const colors=['#ffb3d1','#9d8cff','#5fd4c4','#ffcf6b','#ff8f6b']; let bar='',lg='';
  on.forEach((p,i)=>{ const v=p.kind==='monthly'?p.amt*12*p.yrs:p.amt; bar+=`<i style="width:${v/need*100}%;background:${colors[i%5]}"></i>`; lg+=`<span><b style="background:${colors[i%5]}"></b>${pname(p.id)} ${lk(v)}</span>`; });
  return `${appbar()}${pagehead(t('m1'))}<div class="pad">
  <div class="steps"><i class="on"></i><i></i><i></i></div>
  <h2 style="margin:0 0 4px;color:var(--ink);font-size:21px;line-height:1.2">${t('pmTitle',{n:S.user.name})}</h2><div class="small muted" style="margin-bottom:14px">${t('pmSub')}</div>
  ${S.promises.filter(p=>!p.hidden||p.on).map(p=>`<div class="pm ${p.on?'on':''}"><span class="ib">${ic(p.ic,24)}</span>
    <div style="flex:1"><div class="row sp"><div><div class="big">${pname(p.id)}</div><div class="small muted">${t('pd_'+p.id)}</div></div>${sw(p.on,'ptog',p.id)}</div>
    ${p.on?`<div class="ctl"><label>${p.kind==='monthly'?t('perMonth'):t('outstanding')} <b>${inr(p.amt)}</b></label><input type="range" min="${p.min}" max="${p.max}" step="${p.step}" value="${p.amt}" data-i="pamt" data-p="${p.id}"></div>
      ${p.kind==='monthly'?`<div class="ctl"><label>${t('forYears')} <b>${p.yrs} ${t('yrs')}</b></label><input type="range" min="1" max="30" step="1" value="${p.yrs}" data-i="pyrs" data-p="${p.id}"></div>`:''}`:''}</div></div>`).join('')}
  <div class="sum fade"><small>${t('totalPromises')}</small><div class="n">${lk(need)}</div><div class="bar">${bar}</div><div class="lg">${lg}</div>
    <div class="hr" style="background:rgba(255,255,255,.2)"></div>
    <div class="row sp"><div><small>${t('suggestCover')}</small><div style="font-size:22px;font-weight:900;color:#ffd1e3">${lk(rec)}</div></div>
      <button class="btn sm" style="background:#fff;color:var(--indigo)" data-a="whyopen">${t('whyNum')}</button></div></div>
  <div class="note am">${ic('info',18)}<span>${t('ifNot',{a:inr(on.filter(p=>p.kind==='monthly').reduce((a,p)=>a+p.amt,0))})}</span></div>
  <div style="height:12px"></div>
  <button class="btn mag" data-a="mapdone">${t('seeStart')} ${ic('right',18,2.2)}</button><div style="height:20px"></div></div>`; };

/* ---- 2. START SMALL ---- */
SCR.start=()=>{ const opts=startOptions(), c=chosenCover();
  const copy={floor:['o_floor','o_floors'],full:['o_full','o_fulls'],plus:['o_plus','o_pluss']};
  return `${appbar()}${pagehead(t('m2'))}<div class="pad">
  <div class="steps"><i class="on"></i><i class="on"></i><i></i></div>
  <h2 style="margin:0 0 4px;color:var(--ink);font-size:21px;line-height:1.2">${t('stTitle')}</h2><div class="small muted" style="margin-bottom:14px">${t('stSub')}</div>
  <div class="col">${opts.map(o=>radio(S.startOpt===o.id,'opt',o.id,`${lk(o.cover)} <span class="muted" style="font-weight:700">· ${t(copy[o.id][0])}</span>`,t(copy[o.id][1]),
    `<span style="text-align:right;flex:0 0 auto"><b style="color:var(--magenta);font-size:17px">${o.id==='floor'?'₹'+perDay(o.cover):inr(premium(o.cover))}</b><div class="tiny muted">${o.id==='floor'?t('aDay'):t('aMonth')}</div></span>`)).join('')}</div>
  <div class="card" style="margin-top:14px"><h3>${t('structure')}</h3>
    ${radio(S.planType==='fp','plan','fp',t('planFP'),t('planFPs'),'<span class="pill ok">'+t('recommended')+'</span>')}
    <div style="height:8px"></div>${radio(S.planType==='lv','plan','lv',t('planLevel'),t('planLevels'))}</div>
  <div class="card"><h3>${t('howPay')}</h3><div class="grid2">
    <button class="radio ${S.pay==='upi'?'on':''}" data-a="paym" data-p="upi"><span class="rd"></span><span><b style="color:var(--ink);font-size:13px">UPI AutoPay</b><div class="tiny muted">${t('mthly')}</div></span></button>
    <button class="radio ${S.pay==='sbi'?'on':''}" data-a="paym" data-p="sbi"><span class="rd"></span><span><b style="color:var(--ink);font-size:13px">${t('sbiDebit')}</b><div class="tiny muted">${t('mthly')}</div></span></button></div>
    <div class="row sp" style="margin-top:12px"><div style="flex:1;padding-right:10px"><b style="font-size:13px">${t('salaryDay')}</b><div class="tiny muted">${t('salaryDaySub')}</div></div>${sw(S.consent.salary,'cons','salary')}</div></div>
  <div class="card"><h3>${t('whyPlan')}</h3><div class="why">${t('whyPlanTxt',{a:lk(c),b:inr(premium(c))})}</div></div>
  <div class="note">${ic('info',18)}<span>${t('illus')}</span></div><div style="height:12px"></div>
  <button class="btn mag" data-a="go" data-p="check">${t('contBuy')} · ${inr(premium(c))}/${t('mo')} ${ic('right',18,2.2)}</button><div style="height:20px"></div></div>`; };

/* ---- 2b. BEFORE YOU BUY: health, data consent, a person confirms ---- */
SCR.check=()=>{ const c=chosenCover(); const H=S.health; const yn=(k)=>`<div class="row" style="gap:6px">${['no','yes'].map(v=>`<button class="chip ${H[k]===v?'on':''}" data-a="hl" data-p="${k}:${v}">${t(v)}</button>`).join('')}</div>`;
  return `${appbar()}${pagehead(t('chTitle'))}<div class="pad">
  <div class="steps"><i class="on"></i><i class="on"></i><i class="on"></i></div>
  <div class="card"><h3>${t('chHealth')}</h3>${['tobacco','cond','risky','other'].map(k=>`<div class="row sp" style="padding:8px 0;border-bottom:1px solid #f1eff8"><span class="small" style="flex:1;padding-right:10px;color:var(--ink)">${t('h_'+k)}</span>${yn(k)}</div>`).join('')}</div>
  <div class="card"><h3>${t('chData')}</h3>
    <div class="row sp" style="margin-bottom:12px"><div style="flex:1;padding-right:10px"><b style="font-size:13px">${t('cs1')}</b><div class="tiny muted">${t('cs1s')}</div></div>${sw(S.consent.salary,'cons','salary')}</div>
    <div class="row sp"><div style="flex:1;padding-right:10px"><b style="font-size:13px">${t('cs2')}</b><div class="tiny muted">${t('cs2s')}</div></div>${sw(S.consent.moments,'cons','moments')}</div></div>
  <div class="card"><h3>${t('chHuman')}</h3><div class="small muted" style="margin-bottom:10px">${t('chHumanS')}</div><div class="col">
    ${radio(S.human==='advisor','hum','advisor',t('hAdvisor'),t('hAdvisorS'))}${radio(S.human==='branch','hum','branch',t('hBranch'),t('hBranchS'))}</div></div>
  <div class="note gr">${ic('shield',18)}<span>${t('freeLook')}</span></div><div style="height:12px"></div>
  <button class="btn" data-a="buy">${t('setUp')} · ${inr(premium(c))}</button>
  <div class="tiny muted" style="text-align:center;margin:10px 0 20px">${t('demoPay')}</div></div>`; };

SCR.done=()=>{ const p=S.policy; return `${appbar()}<div class="pad" style="text-align:center">
  <div class="success">${ic('check',44,2.6)}</div><h2 style="margin:0;color:var(--ink)">${t('doneTitle')}</h2>
  <div class="muted small" style="margin:6px 14px 16px">${t('doneSub',{a:lk(p.cover)})}</div>
  <div class="card" style="text-align:left"><div class="kv"><div><label>${t('sumAssured')}</label><b>${lk(p.cover)}</b></div><div><label>${t('premium')}</label><b>${inr(premium(p.cover))}/${t('mo')}</b></div>
    <div><label>${t('policyNoL')}</label><b>${p.no}</b></div><div><label>${t('firstDebit')}</label><b>${fdate(nextDue())}</b></div></div>
    <div class="hr"></div><div class="small muted">${t('humanWill',{w:S.human==='advisor'?t('hAdvisor'):t('hBranch')})}</div></div>
  <button class="btn mag" data-a="go" data-p="family">${ic('key',18)} ${t('tellMaa')}</button><div style="height:10px"></div>
  <button class="btn ghost" data-a="go" data-p="home" data-root="1">${t('toHome')}</button></div>`; };

/* ---- 3. GROWS WITH YOU ---- */
SCR.grows=()=>{ const p=S.policy; if(!p) return noPolicyGate('m3');
  const rec=recommended(), gap=Math.max(0,rec-p.cover);
  const ev=[['home','m_home',S.homeLoan?'done':'now'],['ring','m_wed','todo'],['baby','m_baby','todo'],['raise','m_raise','todo']];
  return `${appbar()}${pagehead(t('m3'))}<div class="pad">
  <div class="steps"><i class="on"></i><i class="on"></i><i class="on"></i></div>
  <h2 style="margin:0 0 4px;color:var(--ink);font-size:21px;line-height:1.2">${t('gwTitle')}</h2><div class="small muted" style="margin-bottom:14px">${t('gwSub')}</div>
  <div class="sum"><div class="row sp"><div><small>${t('youHold')}</small><div class="n" style="font-size:26px">${lk(p.cover)}</div></div><div style="text-align:right"><small>${t('promisesNeed')}</small><div class="n" style="font-size:26px;color:#ffd1e3">${lk(rec)}</div></div></div>
    <div class="bar" style="background:rgba(255,255,255,.2)"><i style="width:${Math.min(100,p.cover/rec*100)}%;background:#5fd4c4"></i></div>
    <small>${gap>0?t('gapTxt',{a:lk(gap)}):t('noGap')}</small></div>
  <div class="sec">${t('momentsTitle')}</div>
  <div class="tl">${ev.map(([i,k,st])=>`<div class="ev ${st}"><div class="card" style="margin:0"><div class="row sp"><b>${t(k)}</b>${st==='done'?`<span class="pill ok">${t('added')}</span>`:`<span class="pill lav">${k==='m_home'?t('fromSBI'):t('youTell')}</span>`}</div>
    <div class="small muted" style="margin-top:4px;line-height:1.4">${t(k+'s')}</div></div></div>`).join('')}</div>
  <div class="note">${ic('shield',18)}<span>${t('fpNote')}</span></div><div style="height:12px"></div>
  ${S.homeLoan?`<div class="note gr">${ic('check',18)}<span>${t('hlDone')}</span></div>`:`<button class="btn mag" data-a="ff">${ic('send',18)} ${t('ffBtn')}</button>
  <div class="tiny muted" style="text-align:center;margin-top:8px">${t('ffNote')}</div>`}<div style="height:20px"></div></div>`; };

/* ---- 4. FAMILY KEY ---- */
SCR.family=()=>{ const p=S.policy; if(!p) return noPolicyGate('m4');
  return `${appbar()}${pagehead(t('m4'))}<div class="pad">
  <div class="steps"><i class="on"></i><i class="on"></i><i class="on"></i></div>
  <h2 style="margin:0 0 4px;color:var(--ink);font-size:21px;line-height:1.2">${t('fkTitle')}</h2><div class="small muted" style="margin-bottom:14px">${t('fkSub')}</div>
  <div class="card"><div class="row sp"><div class="row"><span class="ic" style="width:44px;height:44px;border-radius:50%;background:var(--magenta-l);color:var(--magenta)">${ic('user',22)}</span><div><b style="font-size:15px">${S.nominee.name}</b><div class="small muted">${t('rel_maa')} · ${t('nominee')} ${S.nominee.share}%</div></div></div>${S.nominee.told?`<span class="pill ok">${t('told')}</span>`:`<span class="pill am">${t('notTold')}</span>`}</div></div>
  <div class="sec">${t('waPrev')}</div>
  <div class="wa"><div class="wa-h"><span class="av">M</span>${t('maa')}<span style="margin-left:auto;opacity:.8">${ic('phone',18)}</span></div>
    <div class="wa-b">${t('waMsg')}<div class="wa-card"><div class="top"><small style="opacity:.85">${t('waCardK')}</small><b>${lk(p.cover)}</b><small>SBI Life – Smart Shield Plus · ${p.no.slice(-4)}</small></div><div class="bt">${t('waCardCta')} →</div></div><span class="tm">9:41 ✓✓</span></div></div>
  <button class="btn mag" data-a="send">${ic('send',18)} ${t('waSend')}</button><div style="height:10px"></div>
  <button class="btn ghost" data-a="nomview">${ic('eye',18)} ${t('whatMaaSees')}</button>
  <div class="sec" style="margin-top:18px">${t('claimKit')}</div>
  <div class="card">${['ck1','ck2','ck3','ck4'].map((k,i)=>`<div class="row" style="align-items:flex-start;padding:7px 0"><span class="ic" style="width:26px;height:26px;border-radius:50%;background:var(--lav2);color:var(--indigo);font-weight:900;font-size:12px">${i+1}</span><span class="small" style="color:var(--ink);line-height:1.45">${t(k)}</span></div>`).join('')}
    <div class="hr"></div><div class="row" style="gap:8px"><button class="btn ghost sm" style="flex:1" data-a="go" data-p="human">${ic('user2',16)} ${t('ckHelp')}</button><button class="btn ghost sm" style="flex:1" data-a="toast" data-p="saved">${ic('download',16)} ${t('ckSave')}</button></div></div>
  <div class="note">${ic('lock',18)}<span>${t('fkPriv')}</span></div><div style="height:20px"></div></div>`; };

/* ---- Trust layer: privacy + nudge control, human help, how we use AI ---- */
SCR.privacy=()=>`${appbar()}${pagehead(t('privacyTitle'))}<div class="pad">
  <div class="note">${ic('lock',18)}<span>${t('prIntro')}</span></div><div style="height:12px"></div>
  <div class="card"><h3>${t('prData')}</h3>
    ${[['salary','cs1','cs1s'],['moments','cs2','cs2s'],['wa','cs3','cs3s']].map(([k,a,b])=>`<div class="row sp" style="padding:9px 0;border-bottom:1px solid #f1eff8"><div style="flex:1;padding-right:10px"><b style="font-size:13.5px">${t(a)}</b><div class="tiny muted" style="margin-top:2px;line-height:1.4">${t(b)}</div></div>${sw(S.consent[k],'cons',k)}</div>`).join('')}
    <div class="tiny muted" style="margin-top:10px">${t('prNever')}</div></div>
  <div class="card"><h3>${t('capTitle')}</h3><div class="small muted" style="margin-bottom:10px">${t('capSub')}</div>
    <div class="row" style="gap:8px">${[1,2,4].map(n=>`<button class="chip ${S.cap===n?'on':''}" style="flex:1;text-align:center" data-a="cap" data-p="${n}">${n} / ${t('mo')}</button>`).join('')}</div>
    <div class="tiny muted" style="margin-top:8px">${t('capNote2')}</div></div>
  <div class="card"><h3>${t('yourData')}</h3><div class="row" style="gap:8px"><button class="btn ghost sm" style="flex:1" data-a="toast" data-p="saved">${ic('download',16)} ${t('dlData')}</button><button class="btn ghost sm" style="flex:1" data-a="toast" data-p="deleted">${ic('trash',16)} ${t('delData')}</button></div></div>
  <button class="btn ghost" data-a="go" data-p="ai">${ic('sparkle',18)} ${t('howAi')}</button><div style="height:20px"></div></div>`;

SCR.ai=()=>`${appbar()}${pagehead(t('howAi'))}<div class="pad">
  <div class="hero" style="padding:18px"><span class="wm">${ic('sparkle',110,1.2)}</span><h2 style="font-size:20px;line-height:1.25">${t('aiHead')}</h2></div>
  ${[['calc','ai1'],['chat','ai2'],['cal','ai3'],['user2','ai4']].map(([i,k])=>`<div class="card"><div class="row" style="align-items:flex-start;gap:12px"><span style="color:var(--magenta)">${ic(i,28)}</span><div><h4>${t(k)}</h4><div class="small muted" style="line-height:1.5">${t(k+'s')}</div></div></div></div>`).join('')}
  <div class="note">${ic('info',18)}<span>${t('aiNote')}</span></div><div style="height:20px"></div></div>`;

SCR.human=()=>`${appbar()}${pagehead(t('talkPerson'))}<div class="pad">
  <div class="small muted" style="margin-bottom:12px">${t('hmIntro')}</div>
  ${[['phone','hm1'],['bank','hm2'],['chat','hm3']].map(([i,k])=>`<button class="pm on" style="width:100%;text-align:left" data-a="hmact" data-p="${k}"><span class="ib">${ic(i,24)}</span><div style="flex:1"><div class="big">${t(k)}</div><div class="small muted" style="line-height:1.4;margin-top:2px">${t(k+'s')}</div></div>${ic('right',18)}</button>`).join('')}
  <div class="note">${ic('shield',18)}<span>${t('hmNote')}</span></div></div>`;

SCR.services=()=>`${appbar()}${pagehead(t('t_tc2'))}<div class="pad"><div class="card" style="text-align:center;padding:30px">${t('soon')}</div></div>`;

function noPolicyGate(k){ return `${appbar()}${pagehead(t(k))}<div class="pad"><div class="card" style="text-align:center;padding:28px 18px"><div style="color:var(--indigo)">${ic('seed',54,1.3)}</div>
  <h3 style="margin-top:10px">${t('gateTitle')}</h3><div class="small muted" style="margin-bottom:14px">${t('gateSub')}</div><button class="btn mag" data-a="go" data-p="${S.mapSeen?'start':'promises'}">${t('buildVaada')}</button></div></div>`; }

/* ---------- RENDER + ROUTER ---------- */
let timers=[];
function render(){
  timers.forEach(clearTimeout); timers=[];
  const hideNav=['login','otp'].includes(S.screen);
  $('#screen').innerHTML=(SCR[S.screen]||SCR.home)();
  $('#tabbar').style.display=hideNav?'none':'flex';
  if(!hideNav) nav();
  $('#screen').scrollTop=0;
  if(S.screen==='otp') runOtp();
  document.documentElement.lang=S.lang==='hi'?'hi':'en';
}
function go(s,root){ const map={home:'home',policy:'policy',pay:'pay',profile:'profile'};
  if(root||['home','policy','pay','profile'].includes(s)){ S.stack=[]; } else S.stack.push(S.screen);
  S.screen=s; render(); }
function back(){ S.screen=S.stack.pop()||'home'; render(); }
function runOtp(){ const d='246810'; let i=0; const step=()=>{ if(i<6){ const el=$('#o'+i); if(el){ el.textContent=d[i]; el.className='f'; } i++; timers.push(setTimeout(step,260)); }
  else timers.push(setTimeout(()=>{ S.logged=true; go(S.after||'home',true); if(S.after&&S.after!=='home'){ S.stack=['home']; } },700)); };
  timers.push(setTimeout(step,700)); }

/* ---------- 5. ACTIONS (one delegated click handler; no inline JS) ---------- */
function openSheet(html){ $('#sheet').innerHTML=`<div class="sheet-in"><div class="grab"></div>${html}</div>`; $('#sheet').classList.add('on'); $('#scrim').classList.add('on'); }
function closeSheet(){ $('#sheet').classList.remove('on'); $('#scrim').classList.remove('on'); }
function toast(m){ const el=$('#toast'); el.textContent=m; el.classList.add('on'); clearTimeout(toast.t); toast.t=setTimeout(()=>el.classList.remove('on'),2200); }
function openDrawer(){ $('#drawer').innerHTML=`<div class="dh"><span>${t('mainMenu')}</span><button data-a="closedrawer" style="color:#fff">${ic('x',22)}</button></div>
  <button class="di" data-a="menugo" data-p="vaada" style="background:#fff7fb">${ic('seed',22)}<span style="flex:1">Vaada <span class="new">${t('new')}</span><div class="tiny muted" style="font-weight:400">${t('menuVaada')}</div></span></button>
  <button class="di" data-a="menugo" data-p="services">${ic('buy',22)}<span>${t('t_bo')}</span></button>
  <button class="di" data-a="menugo" data-p="services">${ic('calc',22)}<span>${t('t_tc2')}</span></button>
  <button class="di" data-a="menugo" data-p="services">${ic('online',22)}<span>${t('onlineSvc')}</span></button>
  <button class="di" data-a="menugo" data-p="services">${ic('book',22)}<span style="flex:1">${t('t_kc')}</span>${ic('right',16)}</button>
  <button class="di" data-a="menugo" data-p="services">${ic('link',22)}<span style="flex:1">${t('usefulLinks')}</span>${ic('right',16)}</button>
  <button class="di" data-a="menugo" data-p="services">${ic('pin',22)}<span>${t('t_lu')}</span></button>`;
  $('#drawer').classList.add('on'); $('#dscrim').classList.add('on'); }
function closeDrawer(){ $('#drawer').classList.remove('on'); $('#dscrim').classList.remove('on'); }
function ensurePolicy(){ if(S.hasPolicy) return; S.mapSeen=true; S.hasPolicy=true;
  const c=floorCover(); S.policy={cover:c, no:'SBIL 7741 4821', start:new Date(), term:36}; S.startOpt='floor';
  S.consent={salary:true, moments:true, wa:true}; }

const ACT={
  go(p,el){ if(el&&el.dataset.root) closeSheet(); go(p,!!(el&&el.dataset.root)); },
  back(){ back(); }, toast(p){ toast(t('toast_'+p)); },
  lang(p){ S.lang=p; save(); render(); guideRender(); }, drawer(){ openDrawer(); }, closedrawer(){ closeDrawer(); },
  menugo(p){ closeDrawer(); go(p); },
  otp(p){ S.after=p; go('otp'); },
  tab(p){ S.tab=p; render(); }, svc(){ S.svc=S.svc==='less'?'more':'less'; render(); },
  tog(p){ S[p]=!S[p]; render(); }, cons(p){ S.consent[p]=!S.consent[p]; render(); },
  ptog(p){ const x=S.promises.find(q=>q.id===p); x.on=!x.on; render(); },
  opt(p){ S.startOpt=p; render(); }, plan(p){ S.planType=p; render(); }, paym(p){ S.pay=p; render(); },
  hl(p){ const [k,v]=p.split(':'); S.health[k]=v; render(); }, hum(p){ S.human=p; render(); }, cap(p){ S.cap=+p; render(); },
  mapdone(){ S.mapSeen=true; go('start'); },
  whyopen(){ const on=S.promises.filter(p=>p.on); const sum=needOf();
    openSheet(`<h3 style="margin:0 0 4px;color:var(--ink)">${t('whyNum')}</h3><div class="small muted" style="margin-bottom:10px">${t('whyIntro')}</div>
    ${on.map(p=>`<div class="row sp small" style="padding:6px 0;border-bottom:1px solid #f1eff8"><span>${pname(p.id)}<div class="tiny muted">${p.kind==='monthly'?`${inr(p.amt)} × 12 × ${p.yrs} ${t('yrs')}`:t('lumpsum')}</div></span><b>${lk(p.kind==='monthly'?p.amt*12*p.yrs:p.amt)}</b></div>`).join('')}
    <div class="row sp small" style="padding:8px 0"><span>${t('subtotal')}</span><b>${lk(sum)}</b></div>
    <div class="row sp small" style="padding:2px 0"><span>${t('buffer')}</span><b>+15%</b></div>
    <div class="row sp" style="padding:8px 0;font-size:16px"><b>${t('suggestCover')}</b><b style="color:var(--magenta)">${lk(recommended())}</b></div>
    <div class="note">${ic('calc',18)}<span>${t('whyRule')}</span></div><div style="height:12px"></div><button class="btn" data-a="closesheet">${t('gotIt')}</button>`); },
  closesheet(){ closeSheet(); },
  buy(){ const c=chosenCover(); S.policy={cover:c,no:'SBIL 7741 4821',start:new Date(),term:36}; S.hasPolicy=true; go('done'); S.stack=['home']; },
  ffon(){ S.consent.moments=true; closeSheet(); ACT.ff(); },
  ff(){ if(!S.consent.moments){ openSheet(`<div style="color:var(--magenta);text-align:center">${ic('lock',40,1.5)}</div><h3 style="margin:8px 0 6px;color:var(--ink);text-align:center">${t('cs2')}</h3><div class="small muted" style="text-align:center;line-height:1.5;margin-bottom:14px">${t('needConsent')}</div><button class="btn" data-a="ffon">${t('turnOn')}</button><div style="height:8px"></div><button class="btn ghost" data-a="closesheet">${t('later')}</button>`); return; }
    S.user.age=27; S.user.salary=62000;
    openSheet(`<div class="row" style="gap:10px;margin-bottom:10px"><span style="color:#fff;background:var(--blue);width:38px;height:38px;border-radius:10px" class="ic">${keyhole(26)}</span><div><b>SBI · ${t('now')}</b><div class="tiny muted">${t('ffWhen')}</div></div></div>
    <h3 style="margin:0 0 6px;color:var(--ink)">${t('ffHead')}</h3><div class="small muted" style="line-height:1.5;margin-bottom:12px">${t('ffBody')}</div>
    <button class="btn mag" data-a="ffgo">${t('ffCta')}</button><div style="height:8px"></div><button class="btn ghost" data-a="closesheet">${t('later')}</button>`); },
  ffgo(){ const h=S.promises.find(p=>p.id==='home'); h.on=true; const rec=recommended(); const cur=S.policy.cover; const mid=Math.round((cur+rec)/2/(5*LAKH))*5*LAKH;
    S.stepOpts=[{id:'mid',cover:Math.max(cur+5*LAKH,Math.min(mid,rec))},{id:'rec',cover:rec}];
    openSheet(`<h3 style="margin:0 0 4px;color:var(--ink)">${t('stepHead')}</h3><div class="small muted" style="margin-bottom:12px;line-height:1.5">${t('stepSub',{a:lk(needOf()),b:lk(cur)})}</div>
    <div class="col">${S.stepOpts.map((o,i)=>radio(S.stepSel===o.id||(!S.stepSel&&i===1),'stepsel',o.id,`${t('raiseTo')} ${lk(o.cover)}`,t('stepAdd',{a:lk(o.cover-cur),b:inr(premium(o.cover)-premium(cur))}))).join('')}</div>
    <div class="note gr" style="margin-top:12px">${ic('shield',18)}<span>${t('stepNote')}</span></div><div style="height:12px"></div>
    <button class="btn" data-a="stepconfirm">${t('confirmStep')}</button>`); },
  stepsel(p){ S.stepSel=p; ACT.ffgo(); },
  stepconfirm(){ const o=S.stepOpts.find(x=>x.id===(S.stepSel||'rec')); S.policy.cover=o.cover; S.homeLoan=true; S.stepSel=null; closeSheet(); render(); toast(t('stepDone',{a:lk(o.cover)})); },
  send(){ S.nominee.told=true; render(); openSheet(`<div class="success" style="margin-top:0">${ic('check',44,2.6)}</div><h3 style="text-align:center;margin:0 0 6px;color:var(--ink)">${t('sentTitle')}</h3>
    <div class="small muted" style="text-align:center;line-height:1.5;margin-bottom:14px">${t('sentSub')}</div><button class="btn" data-a="closesheet">${t('gotIt')}</button>`); },
  nomview(){ const p=S.policy; openSheet(`<div class="small muted" style="text-align:center;margin-bottom:8px">${t('maaView')}</div>
    <div class="card" style="box-shadow:none;border:1px solid var(--line)"><div class="row" style="margin-bottom:10px">${keyhole(24)}<b style="color:var(--ink)">${t('vaadaFrom',{n:S.user.name})}</b></div>
    <div class="kv"><div><label>${t('sumAssured')}</label><b>${lk(p.cover)}</b></div><div><label>${t('policyNoL')}</label><b>•••• ${p.no.slice(-4)}</b></div><div><label>${t('insurer')}</label><b>SBI Life</b></div><div><label>${t('status')}</label><b style="color:var(--green)">${t('inforce')}</b></div></div></div>
    <div class="note">${ic('lock',18)}<span>${t('maaNo')}</span></div><div style="height:10px"></div>
    <div class="small" style="color:var(--ink);line-height:1.6"><b>${t('ifNeeded')}</b><br>1. ${t('nv1')}<br>2. ${t('nv2')}<br>3. ${t('nv3')}</div><div style="height:12px"></div><button class="btn" data-a="closesheet">${t('gotIt')}</button>`); },
  hmact(p){ if(p==='hm2'){ openSheet(`<h3 style="margin:0 0 8px;color:var(--ink)">${t('hm2')}</h3>${['Sun','Mon','Tue'].map((d,i)=>`<button class="radio ${i===0?'on':''}" style="margin-bottom:8px" data-a="closesheet"><span class="rd"></span><span><b style="color:var(--ink)">${t('slot'+i)}</b><div class="small muted">SBI · Kothrud, Pune</div></span></button>`).join('')}<button class="btn" data-a="booked">${t('book')}</button>`); }
    else toast(t(p==='hm1'?'toast_callback':'toast_chat')); },
  booked(){ closeSheet(); toast(t('toast_booked')); },
  langsheet(){ openSheet(`<h3 style="margin:0 0 10px;color:var(--ink)">${t('language')}</h3><div class="col">${radio(S.lang==='en','lang2','en','English','')}${radio(S.lang==='hi','lang2','hi','हिन्दी','')}</div>`); },
  lang2(p){ S.lang=p; save(); closeSheet(); render(); guideRender(); },
  reset(){ const l=S.lang; S=fresh(); S.lang=l; closeSheet(); closeDrawer(); go('login',true); }
};
document.addEventListener('click',e=>{ const el=e.target.closest('[data-a]'); if(!el) return; const f=ACT[el.dataset.a]; if(f){ e.preventDefault(); f(el.dataset.p,el); } });
document.addEventListener('input',e=>{ const el=e.target; if(el.dataset&&el.dataset.i){ const p=S.promises.find(q=>q.id===el.dataset.p); const v=+el.value;
  if(el.dataset.i==='pamt') p.amt=v; else p.yrs=v;
  const y=$('#screen').scrollTop; render(); $('#screen').scrollTop=y;
  const again=document.querySelector(`[data-i="${el.dataset.i}"][data-p="${el.dataset.p}"]`); if(again) again.focus(); } });

/* ---------- 6. DEMO GUIDE (laptop only) + fit-to-screen ---------- */
const GUIDE=[['login','g1'],['map','g2'],['start','g3'],['check','g4'],['grows','g5'],['family','g6'],['privacy','g7']];
function guideRender(){ $('#guide').innerHTML=`<h2>${t('gTitle')}</h2><p>${t('gSub')}</p>
  <div class="lg2"><button class="${S.lang==='en'?'on':''}" data-a="lang" data-p="en">English</button><button class="${S.lang==='hi'?'on':''}" data-a="lang" data-p="hi">हिन्दी</button></div>
  ${GUIDE.map(([k,s],i)=>`<button class="gs" data-g="${k}"><span class="nn">${i+1}</span><div><b>${t(s)}</b><span>${t(s+'s')}</span></div></button>`).join('')}
  <button class="gs reset" data-g="reset"><span class="nn">↺</span><div><b>${t('gReset')}</b><span>${t('gResetS')}</span></div></button>`; }
document.addEventListener('click',e=>{ const g=e.target.closest('[data-g]'); if(!g) return; guide(g.dataset.g); });
function guide(k){ closeSheet(); closeDrawer(); const l=S.lang;
  if(k==='login'){ S=fresh(); S.lang=l; go('login',true); return; }
  S.logged=true;
  if(k==='map'){ go('promises',true); S.stack=['home']; }
  if(k==='start'){ S.mapSeen=true; go('start',true); S.stack=['home']; }
  if(k==='check'){ S.mapSeen=true; go('check',true); S.stack=['home','start']; }
  if(k==='grows'){ ensurePolicy(); go('grows',true); S.stack=['home']; }
  if(k==='family'){ ensurePolicy(); go('family',true); S.stack=['home']; }
  if(k==='privacy'){ go('privacy',true); S.stack=['profile']; }
  if(k==='reset'){ ACT.reset(); } }
function fit(){ const framed=window.innerWidth>900&&window.innerHeight>520; document.documentElement.classList.toggle('framed',framed);
  const s=framed? Math.min(1,(window.innerHeight-24)/(898+10)):1; $('#phone').style.transform=framed&&s<1?`scale(${s})`:'none'; $('#phone').style.transformOrigin='center center'; }
function clock(){ const d=new Date(); $('#clock').textContent=((d.getHours()%12)||12)+':'+String(d.getMinutes()).padStart(2,'0'); }
window.addEventListener('resize',fit); fit(); clock(); setInterval(clock,30000); guideRender(); render();
