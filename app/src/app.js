/* Detect the installed Capacitor app so Android system-bar spacing is applied only in the native app. */
if (window.Capacitor && typeof window.Capacitor.isNativePlatform === 'function' && window.Capacitor.isNativePlatform()) document.documentElement.classList.add('native-app');

const STORAGE_KEY='exam-pulse-v1';
const state={page:'home',lang:'en',theme:'system',jobs:[],closedJobs:[],events:[],categories:[],sources:[],sourceChecks:[],results:[],updateFilter:'all',saved:[],tracker:{},profile:null,selectedJob:null,query:'',filters:{region:'',category:'',qualification:'',status:'open'},dataMeta:{lastCheck:null,source:'not-loaded',loading:true,error:null}};
const stages=['Interested','To Apply','Applied','Admit Card','Exam Completed','Result Awaited'];
const dict={
en:{home:'Home',more:'More',updates:'Updates',explore:'Explore jobs',results:'Updates',sourceHealth:'Source health',allUpdates:'All updates',admitCards:'Admit cards',answerKeys:'Answer keys',resultNotices:'Results',closed:'Closed vacancies',closedSub:'Application deadline has passed. These vacancies remain available for reference.',eligibility:'Eligibility',calendar:'Exam calendar',saved:'Saved jobs',tracker:'Application tracker',notifications:'Reminders',profile:'Profile & settings',menu:'MENU',welcome:'Find your next opportunity',sub:'Government recruitment information, with official sources at the centre.',open:'Open applications',closing:'Closing soon',savedCount:'Saved jobs',upcoming:'Upcoming dates',latest:'Recruitment opportunities',viewAll:'View all',browse:'Browse categories',search:'Search post, department or notification number',region:'Region',category:'Category',qualification:'Qualification',all:'All',central:'All India',tn:'Tamil Nadu',status:'Application status',openOnly:'Open only',allStatuses:'All statuses',applyBy:'Apply by',vacancies:'Vacancies',source:'Official source',lastChecked:'Last checked',save:'Save job',unsave:'Remove saved',details:'View details',noJobs:'No published vacancies yet',noJobsSub:'Listings are collected from public and third-party sources. Verify every detail on the recruiting authority’s official website.',demoWarning:'No live recruitment records are currently published. Please check official portals directly.',verified:'Verified',review:'Review required',notVerified:'Not verified',jobDetails:'Recruitment details',notification:'Official notification',apply:'Official application',overview:'Overview',eligibilityTitle:'Your eligibility profile',eligibilitySub:'Enter your details. Results are preliminary and depend on the rules recorded from each official notification.',dob:'Date of birth',degree:'Qualification',discipline:'Discipline / degree',categoryLabel:'Category',preferredRegion:'Preferred region',saveProfile:'Save profile',evaluate:'Check against published jobs',match:'Eligibility result',potential:'Potentially eligible',notEligible:'Not eligible',reviewRequired:'Review required',reason:'Reason',noProfile:'Add your eligibility profile to check matching jobs.',profileSaved:'Profile saved on this device.',events:'Exam and recruitment dates',noEvents:'No verified calendar events yet.',trackerSub:'Follow each opportunity from interest to result.',stage:'Application stage',change:'Update stage',addTracker:'Track this job',emptySaved:'No saved jobs',emptyTracker:'No tracked applications',emptySub:'Save or track a published opportunity to see it here.',reminders:'Local reminders',reminderSub:'Set a reminder for a saved job deadline. Reminders are stored on this device.',setReminder:'Remind me',reminderSet:'Reminder saved locally',noReminders:'No local reminders set.',language:'Language',theme:'Theme',light:'Light',dark:'Dark',system:'System default',export:'Export my data',import:'Import backup',dataPrivacy:'Your profile, saved jobs and tracker remain on this device.',offline:'Offline data',lastSync:'Last data update',noUpdate:'Not recorded',officialNote:'EXAM PULSE is an independent information app, not a government department or recruiting authority. Listings are not authenticated by EXAM PULSE. Verify vacancy details, eligibility, dates and application links directly on the recruiting authority’s official website. Do not rely on this app blindly.',back:'Back',allIndia:'All India',state:'State',salary:'Salary',age:'Age limit',fees:'Application fee',selection:'Selection process',dates:'Important dates',qualificationReq:'Educational qualification',eligibilityReq:'Eligibility',noInfo:'Not stated in structured data — read the official notice.',searchEmpty:'No matching jobs. Try changing your filters.',newReminder:'Choose a deadline reminder',daysBefore:'Days before deadline',oneDay:'1 day',threeDays:'3 days',sevenDays:'7 days',reminderPermission:'Browser notifications are optional. This app cannot guarantee background alerts.',unknown:'Not available',profileName:'Candidate profile',statusPublished:'Published',disclaimer:'Preliminary matching only. Final eligibility is decided by the recruiting authority.'},
ta:{home:'முகப்பு',more:'மேலும்',updates:'புதுப்பிப்புகள்',explore:'வேலைகளைத் தேடு',results:'புதுப்பிப்புகள்',sourceHealth:'ஆதார நிலை',allUpdates:'அனைத்து புதுப்பிப்புகள்',admitCards:'நுழைவுச்சீட்டுகள்',answerKeys:'விடைக்குறிப்புகள்',resultNotices:'தேர்வு முடிவுகள்',closed:'முடிந்த வேலைவாய்ப்புகள்',closedSub:'விண்ணப்பக் கடைசி தேதி முடிந்த வேலைவாய்ப்புகள். குறிப்புக்காக இங்கே இருக்கும்.',eligibility:'தகுதி',calendar:'தேர்வு அட்டவணை',saved:'சேமித்தவை',tracker:'விண்ணப்பக் கண்காணிப்பு',notifications:'நினைவூட்டல்கள்',profile:'சுயவிவரம் & அமைப்புகள்',menu:'பட்டியல்',welcome:'உங்கள் அடுத்த வாய்ப்பைத் தேடுங்கள்',sub:'அதிகாரப்பூர்வ ஆதாரங்களுடன் அரசு வேலைவாய்ப்புத் தகவல்கள்.',open:'விண்ணப்பங்கள் திறந்துள்ளன',closing:'கடைசி தேதி நெருங்குகிறது',savedCount:'சேமித்த வேலைகள்',upcoming:'வரவிருக்கும் தேதிகள்',latest:'ஆட்சேர்ப்பு வாய்ப்புகள்',viewAll:'அனைத்தையும் பார்',browse:'பிரிவுகள்',search:'பதவி, துறை அல்லது அறிவிப்பு எண்ணைத் தேடுங்கள்',region:'பிராந்தியம்',category:'பிரிவு',qualification:'கல்வித்தகுதி',all:'அனைத்தும்',central:'இந்தியா முழுவதும்',tn:'தமிழ்நாடு',status:'விண்ணப்ப நிலை',openOnly:'திறந்தவை மட்டும்',allStatuses:'அனைத்து நிலைகள்',applyBy:'கடைசி நாள்',vacancies:'காலிப்பணியிடங்கள்',source:'அதிகாரப்பூர்வ ஆதாரம்',lastChecked:'கடைசியாகச் சரிபார்த்தது',save:'சேமி',unsave:'சேமிப்பிலிருந்து நீக்கு',details:'விவரங்கள்',noJobs:'வெளியிடப்பட்ட வேலைவாய்ப்புகள் இல்லை',noJobsSub:'பொது மற்றும் மூன்றாம் தரப்பு ஆதாரங்களில் இருந்து தகவல்கள் சேகரிக்கப்படுகின்றன. ஒவ்வொரு விவரத்தையும் சம்பந்தப்பட்ட அதிகாரப்பூர்வ இணையதளத்தில் சரிபார்க்கவும்.',demoWarning:'தற்போது நேரடி ஆட்சேர்ப்பு பதிவுகள் வெளியிடப்படவில்லை. அதிகாரப்பூர்வ இணையதளங்களை நேரடியாகப் பார்க்கவும்.',verified:'சரிபார்க்கப்பட்டது',review:'மீளாய்வு தேவை',notVerified:'சரிபார்க்கப்படவில்லை',jobDetails:'ஆட்சேர்ப்பு விவரங்கள்',notification:'அதிகாரப்பூர்வ அறிவிப்பு',apply:'அதிகாரப்பூர்வ விண்ணப்பம்',overview:'மேலோட்டம்',eligibilityTitle:'உங்கள் தகுதி விவரம்',eligibilitySub:'உங்கள் விவரங்களை உள்ளிடுங்கள். முடிவுகள் முதற்கட்டமானவை; அறிவிப்பில் உள்ள விதிகளைப் பொறுத்தவை.',dob:'பிறந்த தேதி',degree:'கல்வித்தகுதி',discipline:'பட்டம் / பிரிவு',categoryLabel:'வகுப்பு',preferredRegion:'விருப்பமான பிராந்தியம்',saveProfile:'சுயவிவரத்தைச் சேமி',evaluate:'வெளியிடப்பட்ட வேலைகளுடன் ஒப்பிடு',match:'தகுதி முடிவு',potential:'தகுதி இருக்கலாம்',notEligible:'தகுதி இல்லை',reviewRequired:'மீளாய்வு தேவை',reason:'காரணம்',noProfile:'பொருத்தமான வேலைகளைப் பார்க்க முதலில் சுயவிவரத்தைச் சேர்க்கவும்.',profileSaved:'சுயவிவரம் இந்தச் சாதனத்தில் சேமிக்கப்பட்டது.',events:'தேர்வு மற்றும் ஆட்சேர்ப்பு தேதிகள்',noEvents:'சரிபார்க்கப்பட்ட நாட்காட்டி நிகழ்வுகள் இல்லை.',trackerSub:'விருப்பம் முதல் முடிவு வரை விண்ணப்பங்களைக் கண்காணிக்கவும்.',stage:'விண்ணப்ப நிலை',change:'நிலையை மாற்று',addTracker:'கண்காணிப்பில் சேர்',emptySaved:'சேமித்த வேலைகள் இல்லை',emptyTracker:'கண்காணிக்கும் விண்ணப்பங்கள் இல்லை',emptySub:'வெளியிடப்பட்ட வாய்ப்பைச் சேமிக்கவும் அல்லது கண்காணிக்கவும்.',reminders:'உள்ளூர் நினைவூட்டல்கள்',reminderSub:'கடைசி தேதிக்கான நினைவூட்டலைச் சாதனத்தில் அமைக்கவும்.',setReminder:'நினைவூட்டு',reminderSet:'நினைவூட்டல் சாதனத்தில் சேமிக்கப்பட்டது',noReminders:'நினைவூட்டல்கள் அமைக்கப்படவில்லை.',language:'மொழி',theme:'தோற்றம்',light:'ஒளி',dark:'இருள்',system:'சாதன அமைப்பு',export:'எனது தரவை ஏற்றுமதி செய்',import:'காப்புப்பிரதியை இறக்குமதி செய்',dataPrivacy:'உங்கள் சுயவிவரம், சேமித்த வேலைகள் மற்றும் கண்காணிப்பு இந்தச் சாதனத்தில் இருக்கும்.',offline:'ஆஃப்லைன் தரவு',lastSync:'கடைசி தரவு புதுப்பிப்பு',noUpdate:'பதிவு இல்லை',officialNote:'EXAM PULSE ஒரு தனிப்பட்ட தகவல் செயலி; அரசு துறையோ ஆட்சேர்ப்பு ஆணையமோ அல்ல. இங்குள்ள வேலைவாய்ப்பு மற்றும் தேர்வு முடிவுத் தகவல்களை EXAM PULSE உறுதிப்படுத்தவில்லை. விண்ணப்பிக்கும் முன் காலியிடங்கள், தகுதி, தேதிகள் மற்றும் விண்ணப்ப இணைப்புகளை சம்பந்தப்பட்ட அதிகாரப்பூர்வ இணையதளத்தில் நீங்களே சரிபார்க்கவும். இந்தச் செயலியை மட்டும் கண்மூடித்தனமாக நம்ப வேண்டாம்.',back:'பின்னால்',allIndia:'இந்தியா முழுவதும்',state:'மாநிலம்',salary:'சம்பளம்',age:'வயது வரம்பு',fees:'விண்ணப்பக் கட்டணம்',selection:'தேர்வு முறை',dates:'முக்கிய தேதிகள்',qualificationReq:'கல்வித்தகுதி',eligibilityReq:'தகுதி நிபந்தனைகள்',noInfo:'கட்டமைக்கப்பட்ட தரவில் இல்லை — அதிகாரப்பூர்வ அறிவிப்பைப் படிக்கவும்.',searchEmpty:'பொருத்தமான வேலை இல்லை. வடிகட்டிகளை மாற்றிப் பாருங்கள்.',newReminder:'கடைசி தேதிக்கான நினைவூட்டலைத் தேர்வு செய்க',daysBefore:'கடைசித் தேதிக்கு முன் நாட்கள்',oneDay:'1 நாள்',threeDays:'3 நாட்கள்',sevenDays:'7 நாட்கள்',reminderPermission:'உலாவி அறிவிப்புகள் விருப்பமானவை. பின்னணியில் அறிவிப்பு வரும் என உறுதி இல்லை.',unknown:'தகவல் இல்லை',profileName:'விண்ணப்பதாரர் சுயவிவரம்',statusPublished:'வெளியிடப்பட்டது',disclaimer:'முதற்கட்ட பொருத்தம் மட்டுமே. இறுதி தகுதியை ஆட்சேர்ப்பு நிறுவனம் தீர்மானிக்கும்.'}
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
 for(const url of ['https://raw.githubusercontent.com/mahaveerfamily1224-cpu/EXAM-PULSE/main/app/data/closed-jobs.json?refresh='+Date.now(),'./data/closed-jobs.json']){
  try{const feed=await fetchJsonWithTimeout(url,7000);if(Array.isArray(feed.jobs)){state.closedJobs=feed.jobs.filter(j=>j&&j.status!=='rejected');break;}}
  catch(error){console.warn('Could not load closed vacancies from '+url,error);}
 }
 const paths=[['events',['./data/exam-calendar.json']],['categories',['./data/categories.json']],['sources',['./data/sources.json']],['sourceChecks',['./data/source-checks.json']],['results',['https://raw.githubusercontent.com/mahaveerfamily1224-cpu/EXAM-PULSE/main/app/data/published-results.json?refresh='+Date.now(),'./data/published-results.json']]];
 for(const [key,urls] of paths){
  let loaded=false;
  const field={events:'events',categories:'categories',sources:'sources',sourceChecks:'checks',results:'results'}[key];
  for(const url of urls){
   try{
    const data=await fetchJsonWithTimeout(url,7000);
    if(!Array.isArray(data[field]))throw Error('Invalid '+key+' feed schema');
    state[key]=data[field];loaded=true;break;
   }catch(error){console.warn('Could not load '+key+' from '+url,error);}
  }
  if(!loaded&&!Array.isArray(state[key]))state[key]=[];
 }
}
function pageHead(title,sub,action=''){return '<div class="page-head"><div><div class="eyebrow">EXAM PULSE / '+esc(t(state.page))+'</div><h1>'+title+'</h1><p>'+sub+'</p></div>'+action+'</div>'}
function notice(text){return '<div class="notice"><strong>ⓘ '+t('officialNote')+'</strong>'+text+'</div>'}
function allJobs(){return [...state.jobs,...state.closedJobs]}
function getJob(id){return allJobs().find(j=>j.id===id)}
function jobTitle(j){return j.post_title||j.title||t('unknown')}
function deadline(j){return j.application_end||j.last_date||''}
function applicationStatus(j){return window.ExamPulseApplicationState(j)}
function isOpen(j){return applicationStatus(j)==='open'}
function isUpcoming(j){return applicationStatus(j)==='upcoming'}
function isClosed(j){return ['expired','closed'].includes(String(j.status||'').toLowerCase())||applicationStatus(j)==='closed'}
function isClosingSoon(j){const d=deadline(j);if(!d||!isOpen(j))return false;const days=(new Date(d+'T23:59:59')-new Date())/86400000;return days>=0&&days<=7}
function eligibilityText(j){return [j.eligibility_summary,j.age_note,j.experience_note,j.category_note,j.discipline_required?('Discipline: '+j.discipline_required):''].filter(Boolean).join(' · ')}
function card(j){const saved=state.saved.includes(j.id);const eligibility=eligibilityText(j);return '<article class="job-card"><div class="job-main"><div><div class="job-badges">'+(isClosingSoon(j)?'<span class="chip amber">Closing soon</span>':'')+(isUpcoming(j)?'<span class="chip amber">Opens soon</span>':'')+'<span class="chip">'+esc(j.region==='TN'?t('tn'):j.region==='IN'?t('central'):j.region||t('unknown'))+'</span></div><h3 class="job-title">'+esc(jobTitle(j))+'</h3><div class="job-org">'+esc(j.organization||'')+'</div><div class="job-meta">'+(j.vacancies!=null?'<span class="chip">'+t('vacancies')+': '+esc(j.vacancies)+'</span>':'')+'</div>'+(j.qualification_summary?'<div class="job-qualification"><b>'+t('qualificationReq')+':</b> '+esc(j.qualification_summary)+'</div>':'')+(eligibility?'<div class="job-eligibility"><b>'+t('eligibilityReq')+':</b> '+esc(eligibility)+'</div>':'')+'</div><div class="job-side"><div class="deadline">'+t('applyBy')+': <b>'+fmt(deadline(j))+'</b></div><div class="card-actions"><button class="secondary-btn" data-detail="'+esc(j.id)+'">'+t('details')+'</button><button class="save-btn" data-save="'+esc(j.id)+'">'+(saved?'★':'☆')+'</button></div></div></div></article>'}
function empty(icon,title,sub){return '<div class="empty-state"><div class="empty-icon">'+icon+'</div><strong>'+title+'</strong><span>'+sub+'</span></div>'}
function home(){
 const open=state.jobs.filter(isOpen);
 const upcoming=state.jobs.filter(isUpcoming);
 const closing=open.filter(j=>deadline(j)&&((new Date(deadline(j)+'T23:59:59')-new Date())/86400000)<=7);
 const refresh='<button class="secondary-btn" id="refresh-jobs">↻ Refresh listings</button>';
 let listContent='';
 if(open.length)listContent=open.slice(0,6).map(card).join('');
 else if(state.dataMeta.loading)listContent=empty('◌','Loading open vacancies','Collecting current listings from recruitment sources…');
 else if(state.dataMeta.error)listContent=empty('↻','Could not load vacancies',state.dataMeta.error);
 else if(state.jobs.length)listContent=empty('✓','No currently open applications','Check Closed Vacancies for previous notices.');
 else listContent=empty('⌕',t('noJobs'),t('noJobsSub'));
 return pageHead(t('welcome'),t('sub'),refresh+'<button class="primary-btn" data-page="explore">＋ '+t('explore')+'</button>')
 +'<div class="stats-grid"><div class="stat-card"><div class="stat-top">'+t('open')+'</div><div class="stat-number">'+open.length+'</div></div><div class="stat-card"><div class="stat-top">Opening soon</div><div class="stat-number">'+upcoming.length+'</div></div><div class="stat-card"><div class="stat-top">'+t('closing')+'</div><div class="stat-number">'+closing.length+'</div></div><div class="stat-card"><div class="stat-top">'+t('savedCount')+'</div><div class="stat-number">'+state.saved.length+'</div></div></div>'
 +'<section class="panel"><div class="panel-head"><h2>'+t('latest')+'</h2><button class="text-link" data-page="explore">'+t('viewAll')+'</button></div><div class="job-list">'+listContent+'</div></section>'
 +(upcoming.length?'<section class="panel"><div class="panel-head"><h2>Opening soon</h2><span class="chip">'+upcoming.length+'</span></div><div class="job-list">'+upcoming.slice(0,4).map(card).join('')+'</div></section>':'')
 +'<section class="panel"><div class="panel-head"><h2>'+t('browse')+'</h2></div><div class="category-grid">'+state.categories.map(c=>'<button class="category" data-cat="'+esc(c.id)+'"><b>'+esc(state.lang==='ta'?c.name_ta:c.name_en)+'</b><small>'+t('explore')+' →</small></button>').join('')+'</div></section>';
}
function explore(){
 const refresh='<button class="secondary-btn" id="refresh-jobs">↻ Refresh listings</button>';
 return pageHead(t('explore'),t('sub'),refresh)+'<section class="panel"><div class="search-row"><input class="search-input" id="q" value="'+esc(state.query)+'" placeholder="'+t('search')+'"></div><div class="filter-row"><select id="f-region"><option value="">'+t('region')+': '+t('all')+'</option><option value="IN">India</option><option value="TN">Tamil Nadu</option></select><select id="f-category"><option value="">'+t('category')+': '+t('all')+'</option>'+state.categories.map(c=>'<option value="'+esc(c.id)+'">'+esc(state.lang==='ta'?c.name_ta:c.name_en)+'</option>').join('')+'</select><select id="f-status"><option value="open">'+t('openOnly')+'</option><option value="upcoming">Opening soon</option><option value="closed">Closed</option><option value="all">'+t('allStatuses')+'</option></select></div><div id="job-results" class="job-list">'+renderJobResults()+'</div></section>';
}
function renderJobResults(){const q=state.query.toLowerCase();const list=allJobs().filter(j=>(!q||(jobTitle(j)+' '+(j.organization||'')+' '+(j.notification_number||'')).toLowerCase().includes(q))&&(!state.filters.region||j.region===state.filters.region)&&(!state.filters.category||j.category===state.filters.category)&&(state.filters.status==='all'||(state.filters.status==='closed'?isClosed(j):state.filters.status==='upcoming'?isUpcoming(j):isOpen(j))));return list.length?list.map(card).join(''):empty('⌕',t('searchEmpty'),t('noJobsSub'))}
function detail(){
 const j=getJob(state.selectedJob);
 if(!j)return pageHead(t('jobDetails'),t('noJobs'))+empty('⌕',t('noJobs'),t('noJobsSub'));
 const field=(label,value)=>'<div class="detail-field"><small>'+label+'</small><strong>'+esc(value||t('noInfo'))+'</strong></div>';
 const region=j.region==='TN'?t('tn'):j.region==='IN'?t('central'):(j.region||t('unknown'));
 const verification=j.verification_status||(j.verification_checklist?'Reviewed against official notice':'Review required');
 const summary=state.lang==='ta'?(j.summary_ta||j.summary_en):(j.summary_en||j.summary_ta);
 return pageHead(t('jobDetails'),esc(j.organization||''),'<button class="secondary-btn" data-page="explore">← '+t('back')+'</button>')
 +'<section class="panel"><div class="job-badges"><span class="chip">'+esc(verification)+'</span><span class="chip">'+esc(region)+'</span></div>'
 +'<h2>'+esc(jobTitle(j))+'</h2><p>'+esc(j.organization||'')+'</p>'
 +'<p>'+esc(summary||'')+'</p><div class="detail-grid">'
 +field('Notification number',j.notification_number)
 +field(t('vacancies'),j.vacancies)
 +field('Application starts',fmt(j.application_start))
 +field(t('applyBy'),fmt(deadline(j)))
 +field(t('qualificationReq'),j.qualification_summary)
 +field(t('eligibilityReq'),eligibilityText(j))
 +field(t('age'),j.age_min!=null||j.age_max!=null?(j.age_min??'—')+' – '+(j.age_max??'—'):'')
 +field(t('salary'),j.salary_summary)
 +field(t('fees'),j.application_fee_summary||j.application_fee_note)
 +field(t('selection'),j.selection_process)
 +field('Location',j.location)
 +field(t('source'),j.reviewed_by||j.source_id)
 +field('Data note',j.data_note)
 +field(t('lastChecked'),j.last_checked_at?new Date(j.last_checked_at).toLocaleString():'')
 +'</div><div class="detail-actions">'
 +(j.official_notification_url?'<a class="primary-btn" target="_blank" rel="noopener" href="'+esc(j.official_notification_url)+'">'+t('notification')+' ↗</a>':'')
 +(j.application_url?'<a class="secondary-btn" target="_blank" rel="noopener" href="'+esc(j.application_url)+'">'+t('apply')+' ↗</a>':'')
 +'<button class="secondary-btn" data-track="'+esc(j.id)+'">'+t('addTracker')+'</button>'
 +'<button class="secondary-btn" data-remind="'+esc(j.id)+'">'+t('setReminder')+'</button>'
 +'<button class="secondary-btn" data-save="'+esc(j.id)+'">'+(state.saved.includes(j.id)?t('unsave'):t('save'))+'</button>'
 +'</div></section>'+notice(t('disclaimer'));
}
function eligibility(){const p=state.profile||{};return pageHead(t('eligibilityTitle'),t('eligibilitySub'))+'<section class="panel"><form id="profile-form"><div class="form-grid"><div class="field"><label>'+t('dob')+'</label><input type="date" name="dob" value="'+esc(p.dob||'')+'" required></div><div class="field"><label>'+t('degree')+'</label><select name="qualification"><option value="">'+t('all')+'</option>'+['10th pass','12th pass','Diploma','Graduate','Postgraduate','PhD'].map(x=>'<option '+(p.qualification===x?'selected':'')+'>'+x+'</option>').join('')+'</select></div><div class="field"><label>'+t('discipline')+'</label><input name="discipline" value="'+esc(p.discipline||'')+'" placeholder="e.g. Computer Science"></div><div class="field"><label>'+t('categoryLabel')+'</label><select name="category">'+['General','EWS','OBC','SC','ST'].map(x=>'<option '+(p.category===x?'selected':'')+'>'+x+'</option>').join('')+'</select></div><div class="field"><label>'+t('preferredRegion')+'</label><select name="region"><option value="TN" '+(p.region==='TN'?'selected':'')+'>Tamil Nadu</option><option value="IN" '+(p.region==='IN'?'selected':'')+'>All India</option></select></div></div><div class="form-actions"><button class="primary-btn" type="submit">'+t('saveProfile')+'</button><button class="secondary-btn" type="button" id="run-match">'+t('evaluate')+'</button></div></form><div id="match-results"></div></section>'+notice(t('disclaimer'))}
function ageOn(dob,cutoff){if(!dob||!cutoff)return null;const d=new Date(dob),c=new Date(cutoff);let a=c.getFullYear()-d.getFullYear();if(c.getMonth()<d.getMonth()||(c.getMonth()===d.getMonth()&&c.getDate()<d.getDate()))a--;return a}
function calendar(){const events=state.events.slice().sort((a,b)=>(a.date||'').localeCompare(b.date||''));return pageHead(t('calendar'),t('events'))+'<section class="panel"><div class="calendar-list">'+(events.length?events.map(e=>'<div class="calendar-item"><div class="date-block"><b>'+esc((e.date||'').slice(8,10)||'—')+'</b><small>'+esc((e.date||'').slice(5,7)||'—')+'</small></div><div class="calendar-copy"><strong>'+esc(e.title||e.event_type||'')+'</strong><small>'+esc(e.organization||'')+' · '+fmt(e.date)+'</small></div></div>').join(''):empty('▦',t('noEvents'),t('noJobsSub')))+'</div></section>'}
function closed(){const list=state.closedJobs.filter(isClosed);return pageHead(t('closed'),t('closedSub'))+'<section class="panel"><div class="job-list">'+(list.length?list.map(card).join(''):empty('✓','No closed vacancies','Expired applications will appear here automatically.'))+'</div></section>'}
function more(){
 const items=[['closed','✓'],['sourceHealth','◉'],['eligibility','◎'],['calendar','▦'],['tracker','▤'],['notifications','◷'],['profile','⚙']];
 return pageHead(t('more'),state.lang==='ta'?'கூடுதல் கருவிகள் மற்றும் அமைப்புகள்':'More tools and settings')
 +'<section class="panel"><div class="category-grid">'+items.map(([key,icon])=>'<button class="category" data-page="'+key+'"><b>'+icon+' '+t(key)+'</b><small>'+(key==='closed'?t('closedSub'):key==='sourceHealth'?'Portal connectivity and diagnostic status':key==='eligibility'?t('eligibilitySub'):key==='calendar'?t('events'):key==='tracker'?t('trackerSub'):key==='notifications'?t('reminderSub'):t('dataPrivacy'))+'</small></button>').join('')+'</div></section>';
}
function results(){
 const items=state.results.filter(x=>x&&['published','verified'].includes(x.status));
 const groups={all:items,result:items.filter(x=>!['answer_key','admit_card'].includes(x.result_type)),admit_card:items.filter(x=>x.result_type==='admit_card'),answer_key:items.filter(x=>x.result_type==='answer_key')};
 const selected=groups[state.updateFilter]||groups.all;
 const labels={all:t('allUpdates'),result:t('resultNotices'),admit_card:t('admitCards'),answer_key:t('answerKeys')};
 const body=selected.length?selected.map(x=>'<article class="job-card"><div class="job-badges"><span class="chip teal">'+esc(labels[x.result_type]||String(x.result_type||'result').replaceAll('_',' '))+'</span><span class="chip">'+esc(x.region||'IN')+'</span></div><h3>'+esc(x.exam_name||x.title||'Exam update')+'</h3><p>'+esc(x.organization||x.source_name||'Official recruiting authority')+'</p><p>'+esc(x.stage||'Update published')+(x.publication_date?' · '+esc(x.publication_date):'')+'</p><p>'+esc(x.summary||'')+'</p><a class="primary-btn" target="_blank" rel="noopener" href="'+esc(x.official_url||'#')+'">'+(state.lang==='ta'?'அதிகாரப்பூர்வ அறிவிப்பைப் பார்க்க':'View official notice')+' ↗</a></article>').join(''):empty('✓',state.lang==='ta'?'இந்த வகையில் புதுப்பிப்புகள் இல்லை':'No updates in this category',state.lang==='ta'?'சரிபார்க்கப்பட்ட அறிவிப்புகள் கிடைத்ததும் இங்கே தோன்றும்.':'Only published, verified official updates are shown here.');
 return pageHead(t('updates'),state.lang==='ta'?'முடிவுகள், நுழைவுச்சீட்டுகள் மற்றும் விடைக்குறிப்புகள்.':'Results, admit cards and answer keys from verified official notices.')
 +'<section class="panel"><div class="update-tabs">'+Object.entries(labels).map(([key,label])=>'<button class="secondary-btn '+(state.updateFilter===key?'active-filter':'')+'" data-update-filter="'+key+'">'+label+' <span class="chip">'+groups[key].length+'</span></button>').join('')+'</div><div class="job-list">'+body+'</div></section>';
}
function sourceHealth(){
 const checks=Array.isArray(state.sourceChecks)?state.sourceChecks:[];
 const ok=checks.filter(x=>x.status==='ok'||x.error_kind==='ok').length;
 const failed=checks.length-ok;
 const summary={};checks.forEach(x=>{const k=x.error_kind||x.status||'unknown';summary[k]=(summary[k]||0)+1;});
 const regions=[...new Set(checks.map(x=>x.region).filter(Boolean))].sort();
 const selected=document.getElementById('source-health-region')?.value||'';
 const visible=checks.filter(x=>!selected||x.region===selected).sort((a,b)=>(a.status==='ok'?1:0)-(b.status==='ok'?1:0)||String(a.name||'').localeCompare(String(b.name||'')));
 const label=k=>({ok:'Reachable',timeout:'Timed out',http_403:'HTTP 403 · access denied',http_404:'HTTP 404 · not found',ssl_cert_expired:'Expired SSL certificate',ssl_hostname_mismatch:'SSL hostname mismatch',ssl_missing_chain:'Incomplete SSL chain',dns_failure:'DNS failure',connection_reset:'Connection reset',connection_refused:'Connection refused',network_unreachable:'Network unreachable',redirect_outside_allowlist:'Redirect outside allowlist',http_307:'HTTP 307 redirect'})[k]||String(k||'Unknown').replaceAll('_',' ');
 return pageHead(t('sourceHealth'),state.lang==='ta'?'இணையதள அணுகல் நிலை மட்டுமே. இது வேலைவாய்ப்பு இருப்பதை உறுதிப்படுத்தாது.':'Portal reachability only. A reachable portal does not confirm a vacancy.')
 +'<section class="stats-grid"><div class="stat-card"><div class="stat-top">Checked sources</div><div class="stat-number">'+checks.length+'</div></div><div class="stat-card"><div class="stat-top">Reachable</div><div class="stat-number">'+ok+'</div></div><div class="stat-card"><div class="stat-top">Needs attention</div><div class="stat-number">'+failed+'</div></div></section>'
 +'<section class="panel"><div class="panel-head"><h2>Latest source checks</h2><span class="chip">'+esc(state.dataMeta.lastCheck||'Scheduled daily check')+'</span></div><div class="filter-row"><select id="source-health-region"><option value="">All regions</option>'+regions.map(r=>'<option value="'+esc(r)+'" '+(r===selected?'selected':'')+'>'+esc(r)+'</option>').join('')+'</select></div><div class="health-summary">'+Object.entries(summary).sort((a,b)=>b[1]-a[1]).map(([k,n])=>'<span class="chip">'+esc(label(k))+' · '+n+'</span>').join('')+'</div><div class="job-list">'+(visible.length?visible.map(x=>'<article class="job-card"><div class="job-badges"><span class="chip '+((x.status==='ok'||x.error_kind==='ok')?'teal':'amber')+'">'+esc(label(x.error_kind||x.status))+'</span><span class="chip">'+esc(x.region||'Region not set')+'</span>'+(x.http_status?'<span class="chip">HTTP '+esc(x.http_status)+'</span>':'')+'</div><h3 class="job-title">'+esc(x.name||x.source_id)+'</h3><p class="job-org">'+esc(x.note||'No diagnostic detail recorded.')+'</p><p class="job-org">Checked: '+esc(x.checked_at||'Not recorded')+'</p><a target="_blank" rel="noopener" href="'+esc(x.final_url||x.url||'#')+'">Open official portal ↗</a></article>').join(''):empty('✓','No sources match this region','Choose another region.'))+'</div></section>'
 +'<p class="stat-note">Source monitoring checks connectivity and response behaviour only. It does not verify recruitment notices or publish jobs. Errors such as timeouts and HTTP 403 may be caused by cloud-network restrictions.</p>';
}
function saved(){const list=allJobs().filter(j=>state.saved.includes(j.id));return pageHead(t('saved'),t('emptySub'))+'<section class="panel"><div class="job-list">'+(list.length?list.map(card).join(''):empty('☆',t('emptySaved'),t('emptySub')))+'</div></section>'}
function tracker(){const list=allJobs().filter(j=>state.tracker[j.id]);return pageHead(t('tracker'),t('trackerSub'))+'<section class="panel"><div class="job-list">'+(list.length?list.map(j=>'<article class="job-card"><h3>'+esc(jobTitle(j))+'</h3><p>'+esc(j.organization||'')+'</p><label>'+t('stage')+'</label><select data-stage="'+esc(j.id)+'">'+stages.map(s=>'<option '+(state.tracker[j.id]===s?'selected':'')+'>'+s+'</option>').join('')+'</select><button class="text-link" data-detail="'+esc(j.id)+'">'+t('details')+'</button></article>').join(''):empty('▤',t('emptyTracker'),t('emptySub')))+'</div></section>'}
function reminders(){const rows=state.reminders||[];return pageHead(t('reminders'),t('reminderSub'))+notice(t('reminderPermission'))+'<section class="panel">'+(rows.length?rows.map(r=>'<div class="settings-row"><div><strong>'+esc(r.title)+'</strong><small>'+fmt(r.date)+' · '+esc(r.days)+' '+t('daysBefore')+'</small></div><button class="secondary-btn" data-remove-reminder="'+esc(r.id)+'">×</button></div>').join(''):empty('◷',t('noReminders'),t('reminderSub')))+'</section>'}
function render(){document.getElementById('side-nav').innerHTML='<div class="nav-label">'+t('menu')+'</div>'+[['home','⌂'],['explore','⌕'],['results','▣'],['closed','✓'],['eligibility','✓'],['calendar','▦'],['saved','☆'],['tracker','▤'],['notifications','◷'],['profile','⚙']].map(([k,i])=>'<button class="nav-link '+(state.page===k?'active':'')+'" data-page="'+k+'"><span class="nav-icon">'+i+'</span><span>'+t(k)+'</span></button>').join('');document.getElementById('bottom-nav').innerHTML=[['home','⌂','home'],['explore','⌕','explore'],['results','▣','updates'],['saved','☆','saved'],['more','⋯','more']].map(([k,i,label])=>'<button class="nav-link '+(state.page===k||k==='more'&&['closed','sourceHealth','eligibility','calendar','tracker','notifications','profile'].includes(state.page)?'active':'')+'" data-page="'+k+'"><span class="nav-icon">'+i+'</span><span>'+t(label)+'</span></button>').join('');document.getElementById('page-name').textContent=t(state.page);const views={home,explore,results,closed,more,sourceHealth,eligibility,calendar,saved,tracker,notifications:reminders,profile,detail};document.getElementById('view').innerHTML=notice('')+(views[state.page]||home)();document.body.dataset.theme=state.theme;document.documentElement.lang=state.lang;document.getElementById('language-toggle').textContent=state.lang==='en'?'தமிழ்':'English';const ts=document.getElementById('theme-select');if(ts)ts.value=state.theme;wire()}
function safeRender(){try{render()}catch(error){console.error('EXAM PULSE render failed:',error);const root=document.getElementById('view');if(root)root.innerHTML='<section class="panel" role="alert"><h1>Unable to display this screen</h1><p>Please close and reopen EXAM PULSE. If this continues, share error code APP_RENDER_ERROR with support.</p></section>';}}
function toast(s){const el=document.getElementById('toast');el.textContent=s;el.classList.add('show');setTimeout(()=>el.classList.remove('show'),2200)}
function openDetail(id){state.selectedJob=id;go('detail')}
function save(id){state.saved=state.saved.includes(id)?state.saved.filter(x=>x!==id):[...state.saved,id];persist();render()}
function track(id){state.tracker[id]=state.tracker[id]||'Interested';persist();go('tracker')}
function exportData(){const blob=new Blob([JSON.stringify({version:1,profile:state.profile,saved:state.saved,tracker:state.tracker,reminders:state.reminders||[]},null,2)],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='exam-pulse-backup.json';a.click();URL.revokeObjectURL(a.href)}
function importData(file){const r=new FileReader();r.onload=()=>{try{const x=JSON.parse(r.result);if(x.version!==1)throw Error('Unsupported backup');state.profile=x.profile||null;state.saved=Array.isArray(x.saved)?x.saved:[];state.tracker=x.tracker||{};state.reminders=x.reminders||[];persist();render();toast('Backup imported')}catch(e){toast('Invalid EXAM PULSE backup')}};r.readAsText(file)}
function addReminder(id){const j=getJob(id);const date=deadline(j);if(!date){toast(t('noInfo'));return}const raw=window.prompt(t('newReminder')+' (1, 3, 7)', '3');if(raw===null)return;const days=Number(raw);if(![1,3,7].includes(days)){toast('Choose 1, 3 or 7');return}state.reminders=state.reminders||[];state.reminders=state.reminders.filter(r=>r.id!==id);state.reminders.push({id,title:jobTitle(j),date,days,notified:false});persist();toast(t('reminderSet'))}
function wire(){document.querySelectorAll('[data-page]').forEach(b=>b.onclick=()=>go(b.dataset.page));document.querySelectorAll('[data-update-filter]').forEach(b=>b.onclick=()=>{state.updateFilter=b.dataset.updateFilter;render()});const sh=document.getElementById('source-health-region');if(sh)sh.onchange=()=>render();document.querySelectorAll('[data-detail]').forEach(b=>b.onclick=()=>openDetail(b.dataset.detail));document.querySelectorAll('[data-save]').forEach(b=>b.onclick=()=>save(b.dataset.save));document.querySelectorAll('[data-track]').forEach(b=>b.onclick=()=>track(b.dataset.track));document.querySelectorAll('[data-remind]').forEach(b=>b.onclick=()=>addReminder(b.dataset.remind));document.querySelectorAll('[data-cat]').forEach(b=>b.onclick=()=>{state.filters.category=b.dataset.cat;state.page='explore';render();const el=document.getElementById('f-category');if(el)el.value=b.dataset.cat;filter()});const q=document.getElementById('q');if(q)q.oninput=()=>{state.query=q.value;filter()};[['f-region','region'],['f-category','category'],['f-status','status']].forEach(([id,k])=>{const el=document.getElementById(id);if(el){el.value=state.filters[k];el.onchange=()=>{state.filters[k]=el.value;filter()}}});const pf=document.getElementById('profile-form');if(pf)pf.onsubmit=e=>{e.preventDefault();state.profile=Object.fromEntries(new FormData(pf));persist();toast(t('profileSaved'));runMatch()};const rm=document.getElementById('run-match');if(rm)rm.onclick=runMatch;document.querySelectorAll('[data-stage]').forEach(el=>el.onchange=()=>{state.tracker[el.dataset.stage]=el.value;persist();toast('Application stage updated')});const lt=document.getElementById('lang-toggle');if(lt)lt.onclick=()=>{state.lang=state.lang==='en'?'ta':'en';persist();render()};const th=document.getElementById('theme-select');if(th)th.onchange=()=>{state.theme=th.value;persist();render()};const ex=document.getElementById('export-data');if(ex)ex.onclick=exportData;const im=document.getElementById('import-data');if(im)im.onchange=()=>im.files[0]&&importData(im.files[0]);document.querySelectorAll('[data-remove-reminder]').forEach(b=>b.onclick=()=>{state.reminders=state.reminders.filter(x=>x.id!==b.dataset.removeReminder);persist();render()});const refreshButton=document.getElementById('refresh-jobs');if(refreshButton)refreshButton.onclick=()=>{refreshButton.disabled=true;refreshButton.textContent='Refreshing…';loadData().finally(safeRender)};const pushButton=document.getElementById('enable-push');if(pushButton)pushButton.onclick=()=>window.enableExamPulseNotifications?.()}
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
 +'<section class="panel"><h2>'+(ta?'காப்புப்பிரதி':'Backup & restore')+'</h2><p class="muted">'+(ta?'உங்கள் சேமித்த வேலைகள் மற்றும் விண்ணப்பக் கண்காணிப்பை காப்புப்பிரதி எடுக்கலாம்.':'Back up or restore your saved jobs and application tracker on this device.')+'</p>'
 +'<div class="settings-row"><div><strong>'+(ta?'காப்புப்பிரதி ஏற்றுமதி':'Export backup')+'</strong><small>'+(ta?'உங்கள் தனிப்பட்ட தரவை JSON கோப்பாக சேமிக்கவும்.':'Save your personal data as a JSON file.')+'</small></div><button class="secondary-btn" id="export-data">'+t('export')+'</button></div>'
 +'<div class="settings-row"><div><strong>'+(ta?'காப்புப்பிரதி மீட்டமை':'Restore backup')+'</strong><small>'+(ta?'முன்பு ஏற்றுமதி செய்த கோப்பைத் தேர்ந்தெடுக்கவும்.':'Choose a previously exported backup file.')+'</small></div><input type="file" id="import-data" accept="application/json"></div></section>'
 +(push?'<section class="panel"><h2>'+t('notifications')+'</h2>'+push+'</section>':'')
 +'<section class="panel"><h2>'+(ta?'நிர்வாகம்':'Admin tools')+'</h2><p class="muted">'+(ta?'அதிகாரப்பூர்வ வேலைவாய்ப்பு URL-ஐ சமர்ப்பித்து AI draft உருவாக்கவும்.':'Submit an official recruitment URL and generate an AI review draft.')+'</p><a class="primary-btn" href="./admin.html">'+(ta?'வேலை URL சமர்ப்பி':'Submit job URL')+' ↗</a> <a class="secondary-btn" href="./admin-review.html">'+(ta?'வரைவுகளைப் பரிசீலிக்க':'Review drafts')+' ↗</a></section>'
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

window.addEventListener('examPulseNativeBack',()=>{if(state.page==='home'){window.ExamPulseSync?.exitApp?.().catch(()=>{});}else history.back();});
