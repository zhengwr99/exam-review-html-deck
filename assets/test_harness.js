/* test_harness.js — #test 脚手架模板（嵌入课件 </body> 前，或并入主 IIFE）
 * 约定：课件主闭包暴露 window.__runTests；#test 时 load 后延时调用；
 *       报告落 window.__testReport={pass,fail,items:[{ok,n,extra}]} + #testpanel。
 * 原则：断言读真实值（computed style / rect÷scale），不硬编码常数；
 *       全显桩 window.__testFull 只用于版式断言，动图/交互另跑真实模式。
 */
(function(){
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const qs = (q, el) => [...(el || document).querySelectorAll(q)];
  const q1 = (q, el) => (el || document).querySelector(q);
  // 导航：真实模式 jump/META/slides 多在闭包内非全局 → 用翻页键 goTo；
  //       若主闭包愿意暴露 jump 则可直接 jump(i)（#test 内）。
  const curI = () => qs('.slide').findIndex(s => s.classList.contains('on'));
  const key = (k, t) => document.dispatchEvent(new KeyboardEvent(t, {key:k, code:k, bubbles:true, cancelable:true}));
  const tap = async k => { key(k,'keydown'); key(k,'keyup'); };
  const goTo = async n => { let g=0; while(curI()!==n && g++<140){ await tap(curI()<n?'PageDown':'PageUp'); await sleep(115); } return curI(); };
  // 测量助手：一切 rect 除 stage scale
  const scl = () => (+document.querySelector('#stage').dataset.scale) || 1;
  const R = e => { const r=e.getBoundingClientRect(), s=scl();
    return {x:+(r.left/s).toFixed(2), y:+(r.top/s).toFixed(2), w:+(r.width/s).toFixed(2), h:+(r.height/s).toFixed(2)}; };
  const cs = (e, p) => getComputedStyle(e, p || null);
  const fnv = t => { let h=0x811c9dc5; for(let i=0;i<t.length;i++){ h^=t.charCodeAt(i); h=Math.imul(h,0x01000193)>>>0; } return h.toString(16); };
  const txtHash = e => fnv((e.innerText||'').replace(/\s+/g,''));
  // 断言登记
  const res = [];
  const ok = (n, c, x) => res.push({ok:!!c, n:n, extra:String(x==null?'':x)});
  // 示例断言组（按项目替换/扩充；V 组为合卷专项示例）
  async function run(){
    const SL = qs('.slide'); const META = JSON.parse(q1('#meta').textContent);
    ok('V1 屏数=meta', SL.length===META.length, SL.length+'/'+META.length);
    ok('V2 无步进残留', !q1('[data-b]:not([data-b="0"])') && !/bwait/.test(document.body.innerHTML));
    let hidden=[], anim=[];
    for(let i=0;i<SL.length;i++){
      await goTo(i); await sleep(140);
      const bad = qs('.card,.figbox,.row,.cap,.tx',SL[i]).filter(e=>{
        const c=cs(e), r=e.getBoundingClientRect();
        return c.visibility==='hidden'||parseFloat(c.opacity)<0.3||r.width<3||r.height<3; });
      if(bad.length) hidden.push(i+1);
      const run_=SL[i].getAnimations({subtree:true}).filter(a=>a.playState==='running').length;
      if(run_>0 && META[i].focus!=='cover') anim.push(i+1+':'+run_);
    }
    ok('V3 进屏全显', hidden.length===0, hidden.join(','));
    ok('V4 非封面零运行动画', anim.length===0, anim.join(','));
    // 锁卡：相邻态共有块 rect 逐值相等
    const locks={};
    for(let i=0;i<SL.length;i++){ await goTo(i); await sleep(120);
      const c=q1('.card[data-lock]',SL[i]); if(c){ const k=c.dataset.cardkey;
        (locks[k]=locks[k]||[]).push(R(c)); } }
    const lockBad=Object.entries(locks).filter(([k,v])=>v.some(r=>Math.abs(r.x-v[0].x)>0.5||Math.abs(r.y-v[0].y)>0.5||Math.abs(r.w-v[0].w)>0.5||Math.abs(r.h-v[0].h)>0.5));
    ok('V5 锁卡零位移', lockBad.length===0, lockBad.map(x=>x[0]).join(','));
    // 答案页几何：无溢出/行隙>=2/留白>=16（满屏豁免名单按项目填）
    const geoBad=[];
    for(let i=0;i<SL.length;i++){ if(META[i].focus!=='ans') continue;
      await goTo(i); await sleep(140);
      const b=q1('.anscol',SL[i])||q1('.col1',SL[i]); if(!b) continue;
      const host=b.parentElement, hr=host.getBoundingClientRect(), s=scl();
      const rr=qs('.row',b).map(r=>r.getBoundingClientRect()).filter(r=>r.height>0);
      if(b.scrollHeight>b.clientHeight+1) geoBad.push((i+1)+':ovf');
      for(let k=1;k<rr.length;k++) if(rr[k].top<rr[k-1].bottom+2*s-0.5) geoBad.push((i+1)+':gap');
      if(rr[0].top<hr.top+16*s-0.5 || rr[rr.length-1].bottom>hr.bottom-16*s+0.5) geoBad.push((i+1)+':margin');
    }
    ok('V6 答案页几何', geoBad.length===0, geoBad.join(','));
    // 汇总 + 面板
    const fail=res.filter(r=>!r.ok);
    window.__testReport={pass:res.length-fail.length, fail:fail.length, items:res};
    const p=q1('#testpanel'); if(p){ p.classList.add('on');
      p.innerHTML='<h3>自测 '+window.__testReport.pass+'/'+res.length+'</h3>'+
        res.map(r=>(r.ok?'✓ ':'✗ ')+r.n+'<br><span>'+r.extra.slice(0,300)+'</span>').join('<br>'); }
    return window.__testReport;
  }
  window.__harness={sleep,qs,q1,goTo,tap,R,cs,fnv,txtHash,ok};
  window.__runTests=run;
  if(location.hash==='#test') addEventListener('load',()=>setTimeout(run,500));
})();