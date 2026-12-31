/* Detect the installed Capacitor app so Android system-bar spacing is applied only in the native app. */
if (window.Capacitor && typeof window.Capacitor.isNativePlatform === 'function' && window.Capacitor.isNativePlatform()) document.documentElement.classList.add('native-app');

const STORAGE_KEY='exam-pulse-v1';
const state={page:'home',lang:'en',theme:'system',jobs:[],updates:[],events:[],categories:[],sources:[],sourceChecks:[],results:[],saved:[],tracker:{},profile:null,selectedJob:null,query:'',filters:{region:'',category:'',qualification:'',status:'open'},dataMeta:{lastCheck:null,source:'not-loaded',loading:true,error:null}};
const stages=['Interested','To Apply','Applied','Admit Card','Exam Completed','Result Awaited'];
const dict={
en:{home:'Home',explore:'Explore jobs',examUpdates:'Exam updates',results:'Results',closed:'Closed vacancies',closedSub:'Application deadline has passed. These vacancies remain available for reference.',eligibility:'Eligibility',calendar:'Exam calendar',saved:'Saved jobs',tracker:'Application tracker',notifications:'Reminders',profile:'Profile & settings',menu:'MENU',welcome:'Find your next opportunity',sub:'Government recruitment information, with official sources at the centre.',open:'Open applications',closing:'Closing soon',savedCount:'Saved jobs',upcoming:'Upcoming dates',latest:'Recruitment opportunities',browse:'Browse categories',search:'Search post, department or notification number',region:'Region',category:'Category',qualification:'Qualification',all:'All',central:'All India',tn:'Tamil Nadu',status:'Application status',openOnly:'Open only',allStatuses:'All statuses',applyBy:'Apply by',vacancies:'Vacancies',source:'Official source',lastChecked:'Last checked',save:'Save job',unsave:'Remove saved',details:'View details',noJobs:'No published vacancies yet',noJobsSub:'Listings are collected from public and third-party sources. Verify every detail on the recruiting authority’s official website.',demoWarning:'No live recruitment records are currently published. Please check official portals directly.',verified:'Verified',review:'Review required',notVerified:'Not verified',jobDetails:'Recruitment details',notification:'Official notification',apply:'Official application',overview:'Overview',eligibilityTitle:'Your eligibility profile',eligibilitySub:'Enter your details. Results are preliminary and depend on the rules recorded from each official notification.',dob:'Date of birth',degree:'Qualification',discipline:'Discipline / degree',categoryLabel:'Category',preferredRegion:'Preferred region',saveProfile:'Save profile',evaluate:'Check against published jobs',match:'Eligibility result',potential:'Potentially eligible',notEligible:'Not eligible',reviewRequired:'Review required',reason:'Reason',noProfile:'Add your eligibility profile to check matching jobs.',profileSaved:'Profile saved on this device.',events:'Exam and recruitment dates',noEvents:'No verified calendar events yet.',trackerSub:'Follow each opportunity from interest to result.',stage:'Application stage',change:'Update stage',addTracker:'Track this job',emptySaved:'No saved jobs',emptyTracker:'No tracked applications',emptySub:'Save or track a published opportunity to see it here.',reminders:'Local reminders',reminderSub:'Set a reminder for a saved job deadline. Reminders are stored on this device.',setReminder:'Remind me',reminderSet:'Reminder saved locally',noReminders:'No local reminders set.',language:'Language',theme:'Theme',light:'Light',dark:'Dark',system:'System default',export:'Export my data',import:'Import backup',dataPrivacy:'Your profile, saved jobs and tracker remain on this device.',offline:'Offline data',lastSync:'Last data update',noUpdate:'Not recorded',officialNote:'EXAM PULSE is an independent information app, not a government department or recruiting authority. Listings are not authenticated by EXAM PULSE. Verify vacancy details, eligibility, dates and application links directly on the recruiting authority’s official website. Do not rely on this app blindly.',back:'Back',allIndia:'All India',state:'State',salary:'Salary',age:'Age limit',fees:'Application fee',selection:'Selection process',dates:'Important dates',qualificationReq:'Educational qualification',eligibilityReq:'Eligibility',noInfo:'Not stated in structured data — read the official notice.',searchEmpty:'No matching jobs. Try changing your filters.',newReminder:'Choose a deadline reminder',daysBefore:'Days before deadline',oneDay:'1 day',threeDays:'3 days',sevenDays:'7 days',reminderPermission:'Browser notifications are optional. This app cannot guarantee background alerts.',unknown:'Not available',profileName:'Candidate profile',statusPublished:'Published',disclaimer:'Preliminary matching only. Final eligibility is decided by the recruiting authority.'},
ta:{home:'முகப்பு',explore:'வேலைகளைத் தேடு',examUpdates:'தேர்வு அறிவிப்புகள்',results:'தேர்வு முடிவுகள்',closed:'முடிந்த வேலைவாய்ப்புகள்',closedSub:'விண்ணப்பக் கடைசி தேதி முடிந்த வேலைவாய்ப்புகள். குறிப்புக்காக இங்கே இருக்கும்.',eligibility:'தகுதி',calendar:'தேர்வு அட்டவணை',saved:'சேமித்தவை',tracker:'விண்ணப்பக் கண்காணிப்பு',notifications:'நினைவூட்டல்கள்',profile:'சுயவிவரம் & அமைப்புகள்',menu:'பட்டியல்',welcome:'உங்கள் அடுத்த வாய்ப்பைத் தேடுங்கள்',sub:'அதிகாரப்பூர்வ ஆதாரங்களுடன் அரசு வேலைவாய்ப்புத் தகவல்கள்.',open:'விண்ணப்பங்கள் திறந்துள்ளன',closing:'கடைசி தேதி நெருங்குகிறது',savedCount:'சேமித்த வேலைகள்',upcoming:'வரவிருக்கும் தேதிகள்',latest:'ஆட்சேர்ப்பு வாய்ப்புகள்',browse:'பிரிவுகள்',search:'பதவி, துறை அல்லது அறிவிப்பு எண்ணைத் தேடுங்கள்',region:'பிராந்தியம்',category:'பிரிவு',qualification:'கல்வித்தகுதி',all:'அனைத்தும்',central:'இந்தியா முழுவதும்',tn:'தமிழ்நாடு',status:'விண்ணப்ப நிலை',openOnly:'திறந்தவை மட்டும்',allStatuses:'அனைத்து நிலைகள்',applyBy:'கடைசி நாள்',vacancies:'காலிப்பணியிடங்கள்',source:'அதிகாரப்பூர்வ ஆதாரம்',lastChecked:'கடைசியாகச் சரிபார்த்தது',save:'சேமி',unsave:'சேமிப்பிலிருந்து நீக்கு',details:'விவரங்கள்',noJobs:'வெளியிடப்பட்ட வேலைவாய்ப்புகள் இல்லை',noJobsSub:'பொது மற்றும் மூன்றாம் தரப்பு ஆதாரங்களில் இருந்து தகவல்கள் சேகரிக்கப்படுகின்றன. ஒவ்வொரு விவரத்தையும் சம்பந்தப்பட்ட அதிகாரப்பூர்வ இணையதளத்தில் சரிபார்க்கவும்.',demoWarning:'தற்போது நேரடி ஆட்சேர்ப்பு பதிவுகள் வெளியிடப்படவில்லை. அதிகாரப்பூர்வ இணையதளங்களை நேரடியாகப் பார்க்கவும்.',verified:'சரிபார்க்கப்பட்டது',review:'மீளாய்வு தேவை',notVerified:'சரிபார்க்கப்படவில்லை',jobDetails:'ஆட்சேர்ப்பு விவரங்கள்',notification:'அதிகாரப்பூர்வ அறிவிப்பு',apply:'அதிகாரப்பூர்வ விண்ணப்பம்',overview:'மேலோட்டம்',eligibilityTitle:'உங்கள் தகுதி விவரம்',eligibilitySub:'உங்கள் விவரங்களை உள்ளிடுங்கள். முடிவுகள் முதற்கட்டமானவை; அறிவிப்பில் உள்ள விதிகளைப் பொறுத்தவை.',dob:'பிறந்த தேதி',degree:'கல்வித்தகுதி',discipline:'பட்டம் / பிரிவு',categoryLabel:'வகுப்பு',preferredRegion:'விருப்பமான பிராந்தியம்',saveProfile:'சுயவிவரத்தைச் சேமி',evaluate:'வெளியிடப்பட்ட வேலைகளுடன் ஒப்பிடு',match:'தகுதி முடிவு',potential:'தகுதி இருக்கலாம்',notEligible:'தகுதி இல்லை',reviewRequired:'மீளாய்வு தேவை',reason:'காரணம்',noProfile:'பொருத்தமான வேலைகளைப் பார்க்க முதலில் சுயவிவரத்தைச் சேர்க்கவும்.',profileSaved:'சுயவிவரம் இந்தச் சாதனத்தில் சேமிக்கப்பட்டது.',events:'தேர்வு மற்றும் ஆட்சேர்ப்பு தேதிகள்',noEvents:'சரிபார்க்கப்பட்ட நாட்காட்டி நிகழ்வுகள் இல்லை.',trackerSub:'விருப்பம் முதல் முடிவு வரை விண்ணப்பங்களைக் கண்காணிக்கவும்.',stage:'விண்ணப்ப நிலை',change:'நிலையை மாற்று',addTracker:'கண்காணிப்பில் சேர்',emptySaved:'சேமித்த வேலைகள் இல்லை',emptyTracker:'கண்காணிக்கும் விண்ணப்பங்கள் இல்லை',emptySub:'வெளியிடப்பட்ட வாய்ப்பைச் சேமிக்கவும் அல்லது கண்காணிக்கவும்.',reminders:'உள்ளூர் நினைவூட்டல்கள்',reminderSub:'கடைசி தேதிக்கான நினைவூட்டலைச் சாதனத்தில் அமைக்கவும்.',setReminder:'நினைவூட்டு',reminderSet:'நினைவூட்டல் சாதனத்தில் சேமிக்கப்பட்டது',noReminders:'நினைவூட்டல்கள் அமைக்கப்படவில்லை.',language:'மொழி',theme:'தோற்றம்',light:'ஒளி',dark:'இருள்',system:'சாதன அமைப்பு',export:'எனது தரவை ஏற்றுமதி செய்',import:'காப்புப்பிரதியை இறக்குமதி செய்',dataPrivacy:'உங்கள் சுயவிவரம், சேமித்த வேலைகள் மற்றும் கண்காணிப்பு இந்தச் சாதனத்தில் இருக்கும்.',offline:'ஆஃப்லைன் தரவு',lastSync:'கடைசி தரவு புதுப்பிப்பு',noUpdate:'பதிவு இல்லை',officialNote:'EXAM PULSE ஒரு தனிப்பட்ட தகவல் செயலி; அரசு துறையோ ஆட்சேர்ப்பு ஆணையமோ அல்ல. இங்குள்ள வேலைவாய்ப்பு மற்றும் தேர்வு முடிவுத் தகவல்களை EXAM PULSE உறுதிப்படுத்தவில்லை. விண்ணப்பிக்கும் முன் காலியிடங்கள், தகுதி, தேதிகள் மற்றும் விண்ணப்ப இணைப்புகளை சம்பந்தப்பட்ட அதிகாரப்பூர்வ இணையதளத்தில் நீங்களே சரிபார்க்கவும். இந்தச் செயலியை மட்டும் கண்மூடித்தனமாக நம்ப வேண்டாம்.',back:'பின்னால்',allIndia:'இந்தியா முழுவதும்',state:'மாநிலம்',salary:'சம்பளம்',age:'வயது வரம்பு',fees:'விண்ணப்பக் கட்டணம்',selection:'தேர்வு முறை',dates:'முக்கிய தேதிகள்',qualificationReq:'கல்வித்தகுதி',eligibilityReq:'தகுதி நிபந்தனைகள்',noInfo:'கட்டமைக்கப்பட்ட தரவில் இல்லை — அதிகாரப்பூர்வ அறிவிப்பைப் படிக்கவும்.',searchEmpty:'பொருத்தமான வேலை இல்லை. வடிகட்டிகளை மாற்றிப் பாருங்கள்.',newReminder:'கடைசி தேதிக்கான நினைவூட்டலைத் தேர்வு செய்க',daysBefore:'கடைசித் தேதிக்கு முன் நாட்கள்',oneDay:'1 நாள்',threeDays:'3 நாட்கள்',sevenDays:'7 நாட்கள்',reminderPermission:'உலாவி அறிவிப்புகள் விருப்பமானவை. பின்னணியில் அறிவிப்பு வரும் என உறுதி இல்லை.',unknown:'தகவல் இல்லை',profileName:'விண்ணப்பதாரர் சுயவிவரம்',statusPublished:'வெளியிடப்பட்டது',disclaimer:'முதற்கட்ட பொருத்தம் மட்டுமே. இறுதி தகுதியை ஆட்சேர்ப்பு நிறுவனம் தீர்மானிக்கும்.'}
};
const t=k=>dict[state.lang]?.[k]??dict.en[k]??k;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=d=>d?new Date(d+'T00:00:00').toLocaleDateString(state.lang==='ta'?'ta-IN':'en-IN',{day:'numeric',month:'short',year:'numeric'}):t('unknown');
function loadLocal(){try{const x=JSON.parse(localStorage.getItem(STORAGE_KEY)||'{}');state.lang=x.lang||'en';state.theme=x.theme||'system';state.saved=Array.isArray(x.saved)?x.saved:[];state.tracker=x.tracker||{};state.reminders=x.reminders||[];state.profile=x.profile||null;state.reminders=x.reminders||[]}catch{}}
function persist(){localStorage.setItem(STORAGE_KEY,JSON.stringify({lang:state.lang,theme:state.theme,saved:state.saved,tracker:state.tracker,profile:state.profile,reminders:state.reminders||[]}))}
async function fetchJsonWithTimeout(url,timeoutMs=10000){
 const controller=new AbortController();
 const timer=setTimeout(()=>controller.abort(),timeoutMs);
 try{
  const response=await fetch(url,{cache:'no-store',signal:controller.signal});
  if(!response.ok)throw Error('HTTP '+response.status+' for '+url);
  return await response.json();
 }finally{clearTimeout(timer);}
}
function extractPublishedJobs(feed){
 if(!feed||!Array.isArray(feed.jobs))throw Error('Invalid vacancy feed: jobs array missing');
 return feed.jobs.filter(j=>j&&j.status!=='rejected'&&j.status!=='expired'&&j.status!=='closed');
}
async function loadData(){
 state.dataMeta.loading=true;state.dataMeta.error=null;
 let nativeCached=null,selectedFeed=null,selectedJobs=[];
 try{
  if(window.ExamPulseSync){
   try{const cached=await window.ExamPulseSync.getCachedFeed();if(cached?.feed){const parsed=JSON.parse(cached.feed);if(Array.isArray(parsed.jobs)&&parsed.jobs.length)nativeCached=parsed;}}
   catch(e){console.warn('Native cache unavailable',e);}
  }
  const feedSources=[
   ['Live official feed','https://raw.githubusercontent.com/mahaveerfamily1224-cpu/EXAM-PULSE/main/app/data/published-jobs.json?refresh='+Date.now()],
   ['Bundled offline feed','./data/published-jobs.json?build=0.8.1']
  ];
  for(const [label,url] of feedSources){
   try{
    const feed=await fetchJsonWithTimeout(url);
    const jobs=extractPublishedJobs(feed);
    if(jobs.length){selectedFeed=feed;selectedJobs=jobs;state.dataMeta.source=label;break;}
    console.warn(label+' returned no published jobs; trying next source.');
   }catch(error){console.warn(label+' unavailable:',error);}
  }
  if(!selectedJobs.length&&nativeCached){
   const jobs=extractPublishedJobs(nativeCached);
   if(jobs.length){selectedFeed=nativeCached;selectedJobs=jobs;state.dataMeta.source='Android background cache';}
  }
  if(selectedJobs.length){
   state.jobs=selectedJobs;
   state.dataMeta.lastCheck=selectedFeed.generated_at||null;
   if(window.ExamPulseSync)window.ExamPulseSync.cacheFeed({feed:JSON.stringify(selectedFeed),updatedAt:selectedFeed.generated_at||''}).catch(()=>{});
  }else if(!state.jobs.length){
   state.dataMeta.error='The official vacancy feed could not be loaded. Check your connection and tap Refresh.';
   state.dataMeta.source='Feed unavailable';
  }
 }catch(error){
  console.error('Vacancy feed loading failed:',error);
  if(!state.jobs.length)state.dataMeta.error='The official vacancy feed could not be loaded. Tap Refresh to try again.';
 }finally{
  state.dataMeta.loading=false;
 }
 const paths=[['updates','https://raw.githubusercontent.com/mahaveerfamily1224-cpu/EXAM-PULSE/main/app/data/exam-updates.json?refresh='+Date.now()],['events','./data/exam-calendar.json'],['categories','./data/categories.json'],['sources','./data/sources.json'],['sourceChecks','./data/source-checks.json'],['results','https://raw.githubusercontent.com/mahaveerfamily1224-cpu/EXAM-PULSE/main/app/data/published-results.json?refresh='+Date.now()]];
 for(const [key,url] of paths){
  try{
   const data=await fetchJsonWithTimeout(url,7000);
   const field={updates:'updates',events:'events',categories:'categories',sources:'sources',sourceChecks:'checks',results:'results'}[key];
   state[key]=Array.isArray(data[field])?data[field]:[];
  }catch(error){console.warn('Could not load '+key,error);if(!Array.isArray(state[key]))state[key]=[];}
 }
}
function pageHead(title,sub,action=''){return '<div class="page-head"><div><div class="eyebrow">EXAM PULSE / '+esc(t(state.page))+'</div><h1>'+title+'</h1><p>'+sub+'</p></div>'+action+'</div>'}
function notice(text){return '<aside class="notice" aria-label="Disclaimer"><strong>ⓘ Disclaimer</strong><p>'+esc(text||t('officialNote'))+'</p></aside>'}
function getJob(id){return state.jobs.find(j=>j.id===id)}
function jobTitle(j){return j.post_title||j.title||t('unknown')}
function deadline(j){return j.application_end||j.last_date||''}
function applicationStatus(j){return window.ExamPulseApplicationState(j)}
function isOpen(j){return applicationStatus(j)==='open'}
function isUpcoming(j){return applicationStatus(j)==='upcoming'}
function isClosed(j){return applicationStatus(j)==='closed'}
function isClosingSoon(j){const d=deadline(j);if(!d||!isOpen(j))return false;const days=(new Date(d+'T23:59:59')-new Date())/86400000;return days>=0&&days<=7}
function eligibilityText(j){return [j.eligibility_summary,j.age_note,j.experience_note,j.category_note,j.discipline_required?('Discipline: '+j.discipline_required):''].filter(Boolean).join(' · ')}
function qualificationShort(j){const raw=String(j.qualification_summary||j.qualification_level||'').toLowerCase();const tags=[];if(/8th|eighth/.test(raw))tags.push('8th');if(/10th|sslc|tenth/.test(raw))tags.push('10th');if(/12th|hsc|twelfth/.test(raw))tags.push('12th');if(/diploma/.test(raw))tags.push('Diploma');if(/graduate|degree|bachelor|b\.e|b\.tech|professional qualification/.test(raw))tags.push(/b\.e|b\.tech|engineering/.test(raw)?'UG / BE':'UG');if(/postgraduate|post graduate|master|m\.e|m\.tech|mba|mca/.test(raw))tags.push('PG');return [...new Set(tags)].join(' · ')||'Check notice';}
function card(j){const saved=state.saved.includes(j.id);return '<article class="job-card compact-job"><div class="job-main"><div class="compact-job-copy"><div class="job-badges">'+(isClosingSoon(j)?'<span class="chip amber">Closing soon</span>':'')+(isUpcoming(j)?'<span class="chip amber">Opens soon</span>':'')+'<span class="chip">'+esc(j.region==='TN'?t('tn'):j.region==='IN'?t('central'):j.region||t('unknown'))+'</span></div><h3 class="job-title">'+esc(jobTitle(j))+'</h3><div class="job-org">'+esc(j.organization||'')+'</div><div class="compact-meta">'+(j.vacancies!=null?'<span class="chip">'+t('vacancies')+': '+esc(j.vacancies)+'</span>':'')+'<span class="chip qualification-chip">'+esc(qualificationShort(j))+'</span></div></div><div class="job-side"><div class="deadline">'+t('applyBy')+': <b>'+fmt(deadline(j))+'</b></div><div class="card-actions"><button class="secondary-btn" data-detail="'+esc(j.id)+'">'+t('details')+'</button><button class="save-btn" aria-label="'+t('save')+'" data-save="'+esc(j.id)+'">'+(saved?'★':'☆')+'</button></div></div></div></article>'}
function empty(icon,title,sub){return '<div class="empty-state"><div class="empty-icon">'+icon+'</div><strong>'+title+'</strong><span>'+sub+'</span></div>'}
function home(){
 const open=state.jobs.filter(isOpen);
 const upcoming=state.jobs.filter(isUpcoming);
 let listContent='';
 if(open.length)listContent=open.slice(0,8).map(card).join('');
 else if(state.dataMeta.loading)listContent=empty('◌','Loading open vacancies','Loading current recruitment listings…');
 else if(state.dataMeta.error)listContent=empty('↻','Could not load vacancies',state.dataMeta.error);
 else listContent=empty('⌕',t('noJobs'),t('noJobsSub'));
 return pageHead(t('welcome'),t('sub'),'<button class="secondary-btn" id="refresh-jobs">↻ Refresh</button><button class="primary-btn" data-page="explore">＋ '+t('explore')+'</button>')
 +'<section class="panel home-list-panel"><div class="panel-head"><h2>'+t('latest')+'</h2><span class="chip">'+open.length+' open</span></div><div class="job-list">'+listContent+'</div><div class="home-footer-link"><button class="text-link" data-page="explore">View all vacancies →</button></div></section>'
 +(upcoming.length?'<section class="panel"><div class="panel-head"><h2>Opening soon</h2><span class="chip">'+upcoming.length+'</span></div><div class="job-list">'+upcoming.slice(0,3).map(card).join('')+'</div></section>':'');
}
function explore(){
 const refresh='<button class="secondary-btn" id="refresh-jobs">↻ Refresh listings</button>';
 return pageHead(t('explore'),t('sub'),refresh)+'<section class="panel"><div class="search-row"><input class="search-input" id="q" value="'+esc(state.query)+'" placeholder="'+t('search')+'"></div><div class="filter-row"><select id="f-region"><option value="">'+t('region')+': '+t('all')+'</option><option value="IN">India</option><option value="TN">Tamil Nadu</option></select><select id="f-category"><option value="">'+t('category')+': '+t('all')+'</option>'+state.categories.map(c=>'<option value="'+esc(c.id)+'">'+esc(c.name_en)+'</option>').join('')+'</select><select id="f-status"><option value="open">'+t('openOnly')+'</option><option value="upcoming">Opening soon</option><option value="closed">Closed</option><option value="all">'+t('allStatuses')+'</option></select></div><div id="job-results" class="job-list">'+renderJobResults()+'</div></section>';
}
function renderJobResults(){const q=state.query.toLowerCase();const list=state.jobs.filter(j=>(!q||(jobTitle(j)+' '+(j.organization||'')+' '+(j.notification_number||'')).toLowerCase().includes(q))&&(!state.filters.region||j.region===state.filters.region)&&(!state.filters.category||j.category===state.filters.category)&&(state.filters.status==='all'||(state.filters.status==='closed'?isClosed(j):state.filters.status==='upcoming'?isUpcoming(j):isOpen(j))));return list.length?list.map(card).join(''):empty('⌕',t('searchEmpty'),t('noJobsSub'))}
function detail(){
 const j=getJob(state.selectedJob);
 if(!j)return pageHead(t('jobDetails'),t('noJobs'))+empty('⌕',t('noJobs'),t('noJobsSub'));
 const has=v=>v!==null&&v!==undefined&&String(v).trim()!=='';
 const field=(label,value)=>has(value)?'<div class="detail-field"><small>'+label+'</small><strong>'+esc(value)+'</strong></div>':'';
 const dateField=(label,value)=>has(value)?field(label,fmt(value)):'';
 const ageValue=j.age_min!=null||j.age_max!=null?(j.age_min??'')+(j.age_min!=null&&j.age_max!=null?' – ':'')+(j.age_max??''):'';
 const details=[
  field(t('vacancies'),j.vacancies),
  field('Notification number',j.notification_number),
  dateField('Notification date',j.notification_date),
  dateField('Application starts',j.application_start),
  dateField(t('applyBy'),deadline(j)),
  dateField('Exam date',j.exam_date),
  field('Location',j.location),
  field(t('qualificationReq'),j.qualification_summary),
  field(t('eligibilityReq'),eligibilityText(j)),
  field(t('age'),ageValue),
  field(t('salary'),j.salary_summary||j.salary),
  field(t('fees'),j.application_fee_summary||j.application_fee_note),
  field(t('selection'),j.selection_process),
  field('Experience',j.experience_summary||j.experience_note),
  field('Last checked',j.last_checked_at?new Date(j.last_checked_at).toLocaleString():'')
 ].filter(Boolean).join('');
 const links=(j.official_notification_url?'<a class="primary-btn" target="_blank" rel="noopener" href="'+esc(j.official_notification_url)+'">'+t('notification')+' ↗</a>':'')+(j.application_url?'<a class="secondary-btn" target="_blank" rel="noopener" href="'+esc(j.application_url)+'">'+t('apply')+' ↗</a>':'');
 return pageHead(t('jobDetails'),esc(j.organization||''),'<button class="secondary-btn" data-page="explore">← '+t('back')+'</button>')+'<section class="panel"><div class="job-badges">'+(has(j.region)?'<span class="chip">'+esc(j.region==='TN'?t('tn'):j.region==='IN'?t('central'):j.region)+'</span>':'')+'</div><h2>'+esc(jobTitle(j))+'</h2>'+(has(j.organization)?'<p>'+esc(j.organization)+'</p>':'')+'<div class="detail-grid">'+details+'</div><div class="detail-actions">'+links+'<button class="secondary-btn" data-remind="'+esc(j.id)+'">'+t('setReminder')+'</button><button class="secondary-btn" data-save="'+esc(j.id)+'">'+(state.saved.includes(j.id)?t('unsave'):t('save'))+'</button></div></section>'+notice(t('disclaimer'));
}
function eligibility(){const p=state.profile||{};return pageHead(t('eligibilityTitle'),t('eligibilitySub'))+'<section class="panel"><form id="profile-form"><div class="form-grid"><div class="field"><label>'+t('dob')+'</label><input type="date" name="dob" value="'+esc(p.dob||'')+'" required></div><div class="field"><label>'+t('degree')+'</label><select name="qualification"><option value="">'+t('all')+'</option>'+['10th pass','12th pass','Diploma','Graduate','Postgraduate','PhD'].map(x=>'<option '+(p.qualification===x?'selected':'')+'>'+x+'</option>').join('')+'</select></div><div class="field"><label>'+t('discipline')+'</label><input name="discipline" value="'+esc(p.discipline||'')+'" placeholder="e.g. Computer Science"></div><div class="field"><label>'+t('categoryLabel')+'</label><select name="category">'+['General','EWS','OBC','SC','ST'].map(x=>'<option '+(p.category===x?'selected':'')+'>'+x+'</option>').join('')+'</select></div><div class="field"><label>'+t('preferredRegion')+'</label><select name="region"><option value="TN" '+(p.region==='TN'?'selected':'')+'>Tamil Nadu</option><option value="IN" '+(p.region==='IN'?'selected':'')+'>All India</option></select></div></div><div class="form-actions"><button class="primary-btn" type="submit">'+t('saveProfile')+'</button><button class="secondary-btn" type="button" id="run-match">'+t('evaluate')+'</button></div></form><div id="match-results"></div></section>'+notice(t('disclaimer'))}
function ageOn(dob,cutoff){if(!dob||!cutoff)return null;const d=new Date(dob),c=new Date(cutoff);let a=c.getFullYear()-d.getFullYear();if(c.getMonth()<d.getMonth()||(c.getMonth()===d.getMonth()&&c.getDate()<d.getDate()))a--;return a}
function examUpdates(){
 const items=(state.updates||[]).filter(x=>x&&x.status==='published').slice().sort((a,b)=>(b.release_date||'').localeCompare(a.release_date||''));
 const ta=state.lang==='ta';
 const body=items.length?items.map(x=>'<article class="job-card"><div class="job-badges"><span class="chip teal">'+(ta?'ஹால் டிக்கெட் வெளியீடு':'Hall Ticket Released')+'</span><span class="chip">'+esc(x.notification_number||'')+'</span></div><h3>'+esc(x.title||'Exam update')+'</h3><p>'+esc(x.organization||'')+'</p><p>'+(ta?'வெளியீட்டுத் தேதி':'Release date')+': '+fmt(x.release_date)+' · '+(ta?'தேர்வு தேதி':'Exam date')+': '+fmt(x.exam_date)+'</p><p>'+esc(ta?(x.summary_ta||x.summary_en||''):(x.summary_en||''))+'</p><div class="detail-actions"><a class="primary-btn" target="_blank" rel="noopener" href="'+esc(x.download_url||'#')+'">'+(ta?'ஹால் டிக்கெட் பதிவிறக்கம்':'Download Hall Ticket')+' ↗</a><a class="secondary-btn" target="_blank" rel="noopener" href="'+esc(x.official_url||'#')+'">'+(ta?'அதிகாரப்பூர்வ அறிவிப்பு':'Official TNPSC page')+' ↗</a></div></article>').join(''):empty('▣',ta?'தேர்வு அறிவிப்புகள் இல்லை':'No exam updates published yet',ta?'அதிகாரப்பூர்வ தேர்வு அறிவிப்புகள் இங்கே தோன்றும்.':'Official exam announcements will appear here.');
 return pageHead(t('examUpdates'),ta?'ஹால் டிக்கெட், தேர்வு தேதி மற்றும் முக்கிய அறிவிப்புகள்.':'Hall tickets, exam dates and important announcements.')+'<section class="panel"><div class="job-list">'+body+'</div></section>';
}
function calendar(){const events=[];const add=(date,title,organization,url)=>{if(date&&/^\\d{4}-\\d{2}-\\d{2}$/.test(date))events.push({date,title,organization,url});};state.jobs.forEach(j=>{const name=jobTitle(j),org=j.organization||'';add(j.application_start,name+' — Applications open',org,j.official_notification_url);add(deadline(j),name+' — Application deadline',org,j.official_notification_url);add(j.exam_date,name+' — Examination',org,j.official_notification_url);});(state.updates||[]).filter(x=>x&&x.status==='published').forEach(x=>{add(x.exam_date,(x.title||'Exam')+' — Examination',x.organization||'',x.official_url);});const today=new Date().toISOString().slice(0,10);const unique=[...new Map(events.filter(e=>e.date>=today).map(e=>[e.date+'|'+e.title,e])).values()].sort((a,b)=>a.date.localeCompare(b.date));return pageHead(t('calendar'),t('events'))+'<section class="panel"><div class="calendar-list">'+(unique.length?unique.map(e=>'<div class="calendar-item"><div class="date-block"><b>'+esc(e.date.slice(8,10))+'</b><small>'+esc(e.date.slice(5,7))+'</small></div><div class="calendar-copy"><strong>'+esc(e.title)+'</strong><small>'+esc(e.organization)+' · '+fmt(e.date)+(e.url?' · <a target="_blank" rel="noopener" href="'+esc(e.url)+'">Official notice ↗</a>':'')+'</small></div></div>').join(''):empty('▦',t('noEvents'),'Calendar dates appear only when an official job record or exam update contains a valid date.'))+'</div></section>'}
function closed(){const list=state.jobs.filter(isClosed);return pageHead(t('closed'),t('closedSub'))+'<section class="panel"><div class="job-list">'+(list.length?list.map(card).join(''):empty('✓','No closed vacancies','Expired applications will appear here automatically.'))+'</div></section>'}
function results(){
 const items=state.results.filter(x=>x&&['published','verified'].includes(x.status));
 const title=state.lang==='ta'?'தேர்வு முடிவுகள்':'Exam results';
 const sub=state.lang==='ta'?'பொது ஆதாரங்களில் இருந்து சேகரிக்கப்பட்ட தேர்வு முடிவுகள், மதிப்பெண் அட்டைகள் மற்றும் தேர்வுப் பட்டியல் இணைப்புகள். சம்பந்தப்பட்ட ஆணையத்திடம் நேரடியாகச் சரிபார்க்கவும்.':'Result notices, scorecards and selection-list links collected from public sources. Verify directly with the recruiting authority.';
 const body=items.length?items.map(x=>'<article class="job-card"><div class="job-badges"><span class="chip teal">'+esc((x.result_type||'result').replaceAll('_',' '))+'</span><span class="chip">'+esc(x.region||'IN')+'</span></div><h3>'+esc(x.exam_name||x.title||'Exam result')+'</h3><p>'+esc(x.organization||x.source_name||'Official recruiting authority')+'</p><p>'+esc(x.stage||'Result published')+(x.publication_date?' · '+esc(x.publication_date):'')+'</p><a class="primary-btn" target="_blank" rel="noopener" href="'+esc(x.official_url||'#')+'">'+(state.lang==='ta'?'அதிகாரப்பூர்வ முடிவைப் பார்க்க':'View official result')+' ↗</a></article>').join(''):empty('✓',state.lang==='ta'?'தேர்வு முடிவுகள் இன்னும் கிடைக்கவில்லை':'No result updates found yet',state.lang==='ta'?'அதிகாரப்பூர்வமாக சரிபார்த்த பிறகு முடிவுகள் இங்கே தோன்றும்.':'Some result links may be unverified. Check the recruiting authority’s official website before relying on them.');
 return pageHead(title,sub)+'<section class="panel"><div class="job-list">'+body+'</div></section>';
}
function saved(){const list=state.jobs.filter(j=>state.saved.includes(j.id));return pageHead(t('saved'),t('emptySub'))+'<section class="panel"><div class="job-list">'+(list.length?list.map(card).join(''):empty('☆',t('emptySaved'),t('emptySub')))+'</div></section>'}
function tracker(){const list=state.jobs.filter(j=>state.tracker[j.id]);return pageHead(t('tracker'),t('trackerSub'))+'<section class="panel"><div class="job-list">'+(list.length?list.map(j=>'<article class="job-card"><h3>'+esc(jobTitle(j))+'</h3><p>'+esc(j.organization||'')+'</p><label>'+t('stage')+'</label><select data-stage="'+esc(j.id)+'">'+stages.map(s=>'<option '+(state.tracker[j.id]===s?'selected':'')+'>'+s+'</option>').join('')+'</select><button class="text-link" data-detail="'+esc(j.id)+'">'+t('details')+'</button></article>').join(''):empty('▤',t('emptyTracker'),t('emptySub')))+'</div></section>'}
function reminders(){const rows=state.reminders||[];return pageHead(t('reminders'),t('reminderSub'))+notice(t('reminderPermission'))+'<section class="panel">'+(rows.length?rows.map(r=>'<div class="settings-row"><div><strong>'+esc(r.title)+'</strong><small>'+fmt(r.date)+' · '+esc(r.days)+' '+t('daysBefore')+'</small></div><button class="secondary-btn" data-remove-reminder="'+esc(r.id)+'">×</button></div>').join(''):empty('◷',t('noReminders'),t('reminderSub')))+'</section>'}
function render(){document.getElementById('side-nav').innerHTML='<div class="nav-label">'+t('menu')+'</div>'+[['home','⌂'],['explore','⌕'],['examUpdates','▣'],['results','▣'],['closed','✓'],['eligibility','✓'],['calendar','▦'],['saved','☆'],['notifications','◷'],['profile','⚙']].map(([k,i])=>'<button class="nav-link '+(state.page===k?'active':'')+'" data-page="'+k+'"><span class="nav-icon">'+i+'</span><span>'+t(k)+'</span></button>').join('');document.getElementById('bottom-nav').innerHTML=[['home','⌂'],['explore','⌕'],['results','▣'],['closed','✓'],['eligibility','✓'],['calendar','▦'],['profile','⚙']].map(([k,i])=>'<button class="nav-link '+(state.page===k?'active':'')+'" data-page="'+k+'"><span class="nav-icon">'+i+'</span><span>'+t(k)+'</span></button>').join('');document.getElementById('page-name').textContent=t(state.page);const views={home,explore,examUpdates,results,closed,eligibility,calendar,saved,notifications:reminders,profile,detail};document.getElementById('view').innerHTML=(views[state.page]||home)();document.body.dataset.theme=state.theme;document.documentElement.lang=state.lang;document.getElementById('language-toggle').textContent=state.lang==='en'?'தமிழ்':'English';const ts=document.getElementById('theme-select');if(ts)ts.value=state.theme;wire()}
function safeRender(){try{render()}catch(error){console.error('EXAM PULSE render failed:',error);const root=document.getElementById('view');if(root)root.innerHTML='<section class="panel" role="alert"><h1>Unable to display this screen</h1><p>Please close and reopen EXAM PULSE. If this continues, share error code APP_RENDER_ERROR with support.</p></section>';}}
function toast(s){const el=document.getElementById('toast');el.textContent=s;el.classList.add('show');setTimeout(()=>el.classList.remove('show'),2200)}
function openDetail(id){state.selectedJob=id;go('detail')}
function save(id){state.saved=state.saved.includes(id)?state.saved.filter(x=>x!==id):[...state.saved,id];persist();render()}
function track(id){state.tracker[id]=state.tracker[id]||'Interested';persist();go('tracker')}
function exportData(){const blob=new Blob([JSON.stringify({version:1,profile:state.profile,saved:state.saved,tracker:state.tracker,reminders:state.reminders||[]},null,2)],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='exam-pulse-backup.json';a.click();URL.revokeObjectURL(a.href)}
function importData(file){const r=new FileReader();r.onload=()=>{try{const x=JSON.parse(r.result);if(x.version!==1)throw Error('Unsupported backup');state.profile=x.profile||null;state.saved=Array.isArray(x.saved)?x.saved:[];state.tracker=x.tracker||{};state.reminders=x.reminders||[];persist();render();toast('Backup imported')}catch(e){toast('Invalid EXAM PULSE backup')}};r.readAsText(file)}
function addReminder(id){const j=getJob(id);const date=deadline(j);if(!date){toast(t('noInfo'));return}const raw=window.prompt(t('newReminder')+' (1, 3, 7)', '3');if(raw===null)return;const days=Number(raw);if(![1,3,7].includes(days)){toast('Choose 1, 3 or 7');return}state.reminders=state.reminders||[];state.reminders=state.reminders.filter(r=>r.id!==id);state.reminders.push({id,title:jobTitle(j),date,days,notified:false});persist();toast(t('reminderSet'))}
function wire(){document.querySelectorAll('[data-page]').forEach(b=>b.onclick=()=>go(b.dataset.page));document.querySelectorAll('[data-detail]').forEach(b=>b.onclick=()=>openDetail(b.dataset.detail));document.querySelectorAll('[data-save]').forEach(b=>b.onclick=()=>save(b.dataset.save));document.querySelectorAll('[data-track]').forEach(b=>b.onclick=()=>track(b.dataset.track));document.querySelectorAll('[data-remind]').forEach(b=>b.onclick=()=>addReminder(b.dataset.remind));document.querySelectorAll('[data-cat]').forEach(b=>b.onclick=()=>{state.filters.category=b.dataset.cat;state.page='explore';render();const el=document.getElementById('f-category');if(el)el.value=b.dataset.cat;filter()});const q=document.getElementById('q');if(q)q.oninput=()=>{state.query=q.value;filter()};[['f-region','region'],['f-category','category'],['f-status','status']].forEach(([id,k])=>{const el=document.getElementById(id);if(el){el.value=state.filters[k];el.onchange=()=>{state.filters[k]=el.value;filter()}}});const pf=document.getElementById('profile-form');if(pf)pf.onsubmit=e=>{e.preventDefault();state.profile=Object.fromEntries(new FormData(pf));persist();toast(t('profileSaved'));runMatch()};const rm=document.getElementById('run-match');if(rm)rm.onclick=runMatch;document.querySelectorAll('[data-stage]').forEach(el=>el.onchange=()=>{state.tracker[el.dataset.stage]=el.value;persist();toast('Application stage updated')});const lt=document.getElementById('lang-toggle');if(lt)lt.onclick=()=>{state.lang=state.lang==='en'?'ta':'en';persist();render()};const th=document.getElementById('theme-select');if(th)th.onchange=()=>{state.theme=th.value;persist();render()};const ex=document.getElementById('export-data');if(ex)ex.onclick=exportData;const im=document.getElementById('import-data');if(im)im.onchange=()=>im.files[0]&&importData(im.files[0]);document.querySelectorAll('[data-remove-reminder]').forEach(b=>b.onclick=()=>{state.reminders=state.reminders.filter(x=>x.id!==b.dataset.removeReminder);persist();render()});const refreshButton=document.getElementById('refresh-jobs');if(refreshButton)refreshButton.onclick=()=>{refreshButton.disabled=true;refreshButton.textContent='Refreshing…';loadData().finally(safeRender)};const pushButton=document.getElementById('enable-push');if(pushButton)pushButton.onclick=()=>window.enableExamPulseNotifications?.()}
function filter(){const box=document.getElementById('job-results');if(box)box.innerHTML=renderJobResults();wireCards()}
function wireCards(){document.querySelectorAll('[data-detail]').forEach(b=>b.onclick=()=>openDetail(b.dataset.detail));document.querySelectorAll('[data-save]').forEach(b=>b.onclick=()=>save(b.dataset.save))}
document.getElementById('language-toggle').onclick=()=>{state.lang=state.lang==='en'?'ta':'en';persist();render()};document.getElementById('theme-toggle').onclick=()=>{state.theme=state.theme==='dark'?'light':'dark';persist();render()};document.getElementById('profile-shortcut').onclick=()=>go('profile');document.getElementById('menu-toggle').onclick=()=>document.querySelector('.sidebar').classList.toggle('open');
window.addEventListener('visibilitychange',()=>{if(!document.hidden)loadData().then(safeRender)});window.addEventListener('examPulseSyncRequested',()=>loadData().then(safeRender));loadLocal();checkDueReminders();safeRender();loadData().finally(safeRender);if('serviceWorker' in navigator)navigator.serviceWorker.register('./sw.js').catch(()=>{});


/* EXAM PULSE Phase 5–8 quality upgrades: offline-first UI, safer matching and Android navigation. */
function profile(){
 const ta=state.lang==='ta';
 const push=window.EXAM_PULSE_FCM_ENABLED
  ? '<div class="settings-row"><div><strong>'+(ta?'புதிய வேலை அறிவிப்புகள்':'New job alerts')+'</strong><small>'+(ta?'புதிய அதிகாரப்பூர்வ வேலைகள் வெளியிடப்படும் போது அறிவிப்பைப் பெறுங்கள்.':'Get notified when new official vacancies are published.')+'</small></div><button class="secondary-btn" id="enable-push">'+(ta?'இயக்கு':'Enable')+'</button></div>'
  : '';
 return pageHead(t('profile'),ta?'உங்கள் பயன்பாட்டு விருப்பங்களை நிர்வகிக்கவும்.':'Manage your app preferences.')
 +'<section class="panel"><h2>'+(ta?'விருப்பங்கள்':'Preferences')+'</h2>'
 +'<div class="settings-row"><div><strong>'+t('language')+'</strong><small>'+(ta?'பயன்பாட்டின் மொழியைத் தேர்வு செய்யவும்.':'Choose your app language.')+'</small></div><button class="secondary-btn" id="lang-toggle">'+(state.lang==='en'?'தமிழ்':'English')+'</button></div>'
 +'<div class="settings-row"><div><strong>'+(ta?'தோற்றம்':'Appearance')+'</strong><small>'+(ta?'Light, Dark அல்லது சாதன அமைப்பு.':'Light, dark or follow your device.')+'</small></div><select id="theme-select"><option value="system">'+t('system')+'</option><option value="light">'+t('light')+'</option><option value="dark">'+t('dark')+'</option></select></div></section>'
 +'<section class="panel"><h2>'+(ta?'காப்புப்பிரதி':'Backup & restore')+'</h2><p class="muted">'+(ta?'உங்கள் சேமித்த வேலைகள் மற்றும் விண்ணப்பக் கண்காணிப்பை காப்புப்பிரதி எடுக்கலாம்.':'Back up or restore your saved jobs and preferences on this device.')+'</p>'
 +'<div class="settings-row"><div><strong>'+(ta?'காப்புப்பிரதி ஏற்றுமதி':'Export backup')+'</strong><small>'+(ta?'உங்கள் தனிப்பட்ட தரவை JSON கோப்பாக சேமிக்கவும்.':'Save your personal data as a JSON file.')+'</small></div><button class="secondary-btn" id="export-data">'+t('export')+'</button></div>'
 +'<div class="settings-row"><div><strong>'+(ta?'காப்புப்பிரதி மீட்டமை':'Restore backup')+'</strong><small>'+(ta?'முன்பு ஏற்றுமதி செய்த கோப்பைத் தேர்ந்தெடுக்கவும்.':'Choose a previously exported backup file.')+'</small></div><input type="file" id="import-data" accept="application/json"></div></section>'
 +(push?'<section class="panel"><h2>'+t('notifications')+'</h2>'+push+'</section>':'')
 +'<section class="panel"><h2>'+(ta?'நிர்வாகம்':'Admin tools')+'</h2><p class="muted">'+(ta?'அதிகாரப்பூர்வ வேலைவாய்ப்பு URL-ஐ சமர்ப்பித்து AI draft உருவாக்கவும்.':'Submit an official recruitment URL and generate an AI review draft.')+'</p><a class="primary-btn" href="./admin.html">'+(ta?'வேலை URL சமர்ப்பி':'Submit job URL')+' ↗</a></section>'
 +'<p class="muted" style="text-align:center;font-size:12px">EXAM PULSE · '+(ta?'உங்கள் வேலைவாய்ப்பு துணை':'Your recruitment companion')+'</p>'
 +'<p class="muted" style="text-align:center;font-size:12px"><a href="./privacy.html">Privacy policy</a> · <a href="https://github.com/mahaveerfamily1224-cpu/EXAM-PULSE/issues/new?title=Privacy%20request">Privacy contact</a></p>';
}
function assess(j,p){
 if(!p)return {status:'review',reasons:[t('noProfile')]};
 const reasons=[];let uncertain=false;
 if(j.region&&p.region==='TN'&&j.region!=='TN'&&j.region!=='IN')reasons.push('Region preference does not match.');
 const ranks={'10th pass':1,'12th pass':2,'diploma':3,'graduate':4,'postgraduate':5,'phd':6};
 const required=String(j.qualification_level||j.qualification_summary||'').toLowerCase();
 const actual=String(p.qualification||'').toLowerCase();
 const reqRank=Object.entries(ranks).find(([k])=>required.includes(k))?.[1];
 const actualRank=ranks[actual];
 if(reqRank&&actualRank){if(actualRank<reqRank)reasons.push('Recorded education level is below the stated minimum.');}
 else uncertain=true;
 if(j.discipline_required){if(!p.discipline)uncertain=true;else if(!String(p.discipline).toLowerCase().includes(String(j.discipline_required).toLowerCase()))uncertain=true;}
 if(j.age_min!=null||j.age_max!=null){
  const age=ageOn(p.dob,j.age_cutoff_date||j.notification_date);
  if(age==null)uncertain=true;
  else if((j.age_min!=null&&age<j.age_min)||(j.age_max!=null&&age>j.age_max))uncertain=true;
  if(p.category&&p.category!=='General'&&j.age_relaxation_by_category)uncertain=true;
 }else uncertain=true;
 if(j.category_restrictions)uncertain=true;
 if(reasons.length)return {status:'no',reasons};
 return {status:uncertain?'review':'yes',reasons:uncertain?['Some notification-specific rules or relaxations need manual review.']:['Recorded minimum criteria appear to match.']};
}
function runMatch(){
 const box=document.getElementById('match-results');if(!box)return;
 if(!state.profile){box.innerHTML='<p>'+t('noProfile')+'</p>';return;}
 const matches=state.jobs.map(j=>({j,r:assess(j,state.profile)})).sort((a,b)=>({yes:0,review:1,no:2}[a.r.status]-{yes:0,review:1,no:2}[b.r.status]));
 box.innerHTML='<h3>'+t('match')+'</h3>'+matches.map(({j,r})=>'<div class="match-card"><strong>'+esc(jobTitle(j))+'</strong><span class="chip '+(r.status==='yes'?'teal':r.status==='no'?'amber':'')+'">'+(r.status==='yes'?t('potential'):r.status==='no'?t('notEligible'):t('reviewRequired'))+'</span><small>'+t('reason')+': '+esc(r.reasons.join(' '))+'</small><button class="text-link" data-detail="'+esc(j.id)+'">'+t('details')+' →</button></div>').join('')+'<p class="stat-note">'+t('disclaimer')+'</p>';
 wireCards();
}
function go(p){
 const previous=state.page;state.page=p;document.querySelector('.sidebar')?.classList.remove('open');
 try{history.pushState({page:p},'', '#'+p);}catch{}
 render();window.scrollTo(0,0);
}
try{history.replaceState({page:state.page},'','#home');}catch{}
window.addEventListener('popstate',event=>{state.page=event.state?.page||'home';document.querySelector('.sidebar')?.classList.remove('open');render();});
function localDay(){const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');}
function checkDueReminders(){
 const today=localDay();
 (state.reminders||[]).forEach(r=>{
  const target=new Date(r.date+'T00:00:00');target.setDate(target.getDate()-Number(r.days));
  const due=target.getFullYear()+'-'+String(target.getMonth()+1).padStart(2,'0')+'-'+String(target.getDate()).padStart(2,'0');
  if(due<=today&&!r.notified){r.notified=true;toast(r.title+' — '+t('reminderSet'));if('Notification' in window&&Notification.permission==='granted')new Notification('EXAM PULSE',{body:r.title+' deadline reminder'});}
 });
 persist();
}
