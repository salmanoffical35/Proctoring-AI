const API = localStorage.getItem('api') || 'http://localhost:8000/api';
let token = ''; let sessionId = null; let stream = null; let timer = null;

async function api(path, method='GET', body=null){
 const res = await fetch(API+path,{method,headers:{'Content-Type':'application/json', ...(token?{Authorization:`Bearer ${token}`}:{})},body: body?JSON.stringify(body):null});
 if(!res.ok) throw new Error(await res.text()); return res.json();
}

async function register(){await api('/auth/register','POST',{name:name.value,email:email.value,password:password.value,role:role.value});alert('Registered');}
async function login(){const r=await api('/auth/login','POST',{email:email.value,password:password.value});token=r.access_token;localStorage.setItem('token',token);auth.classList.add('hidden');if(role.value==='admin'){dashboard.classList.remove('hidden');loadAlerts();}else{exam.classList.remove('hidden');startCamera();}}
async function startCamera(){stream = await navigator.mediaDevices.getUserMedia({video:true,audio:false});video.srcObject=stream;}
async function startExam(){const r = await api('/exam/start','POST',{exam_name:examName.value||'Final Exam'});sessionId=r.id;timer=setInterval(sendFrame,1500);}
async function sendFrame(){if(!sessionId)return;const c=canvas; c.width=video.videoWidth; c.height=video.videoHeight; c.getContext('2d').drawImage(video,0,0); const frame=c.toDataURL('image/jpeg',0.6); const r=await api(`/exam/${sessionId}/frame`,'POST',{frame}); risk.textContent=r.risk_score.toFixed(1); alerts.innerHTML=r.alerts.map(a=>`<li>${new Date().toLocaleTimeString()} - ${a.type} (${a.confidence.toFixed(2)})</li>`).join('');}
async function endExam(){clearInterval(timer); if(sessionId) await api(`/exam/${sessionId}/end`,'POST',{}); alert('Exam ended');}
async function loadAlerts(){const r=await api('/admin/alerts');adminAlerts.innerHTML=r.map(a=>`<li>${a.created_at} | Session ${a.session_id} | ${a.alert_type} | ${a.details}</li>`).join('');}
