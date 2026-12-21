(() => {
  'use strict';
  function add(parent,tag,attributes={},text=''){
    const node=document.createElement(tag);
    Object.entries(attributes).forEach(([key,value])=>node.setAttribute(key,value));
    node.textContent=text;
    parent.append(node);
    return node;
  }
  const format=x=>Number.isFinite(x)?Number(x.toPrecision(5)).toString():'unobserved';
  const base=(x,y,r=6,cl='base')=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" class="'+cl+'"/>';
  const line=(x,y,u,v,cl='')=>'<line x1="'+x+'" x2="'+u+'" y1="'+y+'" y2="'+v+'" class="'+cl+'"/>';
  const text=(x,y,str)=>'<text x="'+x+'" y="'+y+'">'+str+'</text>';
  const special={
    A5:['Shift in columns',0,6,1,1,d=>{
      let g='';
      for(let j=0;j<10;j++)for(let i=0;i<18;i++){
        const a=i<12,b=i>=d&&i<12+d;
        const colour=a&&b?'#097c79':a?'#4381c5':b?'#c96637':'#a0adb426';
        g+='<rect x="'+(51+i*21)+'" y="'+(5+j*18)+'" width="19" height="16" fill="'+colour+'"/>';
      }
      return [g+text(53,208,'One section   ·   12 × 10 voxels per mask'),format(d/2)+' mm   ·   '+((12-d)*60)+' voxels in common   ·   Dice '+format((12-d)/12)];
    }],
    B5:['Neighbourhood radius',0.8,1.65,0.01,1.1,r=>{
      const xy=[[75,30],[215,30],[75,170],[215,170],[425,35]];
      let g='',edges=0;
      for(let i=0;i<4;i++)for(let j=i+1;j<4;j++){
        const [x,y]=xy[i],[u,v]=xy[j];
        if(Math.hypot(u-x,v-y)/140<=r+1e-10){g+=line(x,y,u,v,'guide');edges++;}
      }
      xy.forEach(([x,y],j)=>{g+=base(x,y,9,j===4?'focus':'base');});
      return [g+text(324,70,'Isolated object')+text(246,192,'Position shown schematically'),edges+' edges   ·   mean degree '+format(2*edges/5)+' for all five objects, '+format(edges/2)+' in the square'];
    }],
    C2:['White reference',260,650,5,490,w=>{
      const x=v=>30+420*v/700;
      let g='';
      [[10,31,'Dark'],[250,99,'Signal'],[w,167,'White']].forEach(([val,y,l])=>{
        g+=line(30,y+14,450,y+14)+line(30,y+14,x(val),y+14,'guide')+base(x(val),y+14,7,l==='White'?'focus':'base')+text(30,y-4,l+'  '+val);
      });
      return [g,'Relative signal   '+format(240/(w-10))+'   ·   corrected reference   '+(w-10)];
    }],
    D6:['Frames per second',5,80,1,20,f=>{
      const height=t=>80*Math.exp(-(((t-.375)/.065)**2));
      let g='',peak=0,pts=[];
      for(let i=0;i<300;i++)g+=line(25+1.4*i,185-2*height(i/300),26.4+1.4*i,185-2*height((i+1)/300),'guide');
      for(let j=0;j<=f;j++){const h=height(j/f);peak=Math.max(peak,h);pts.push([25+420*j/f,h]);}
      for(const [x,h] of pts)g+=base(x,185-2*h,4,h===peak?'focus':'base');
      return [g+text(27,209,'0 s')+text(415,209,'1 s'),'Observed peak   '+format(peak)+' mm   ·   difference from 80 mm   '+format(80-peak)+' mm'];
    }],
    P4:['Frame',1,5,1,3,n=>{
      const data=[[4,0,0],[2,2,0],[0,0,0],[0,2,2],[0,0,4]][n-1];
      let g='',s=0;
      data.forEach((v,i)=>{
        const x=75+i*165;
        g+=base(x,91,46)+(v?base(x,91,7*v,'focus'):'')+text(x-17,171,(10*i)+' mm');
        s+=v*i*10;
      });
      const sum=data.reduce((a,b)=>a+b,0);
      if(sum)g+=line(75+16.5*s/sum,19,75+16.5*s/sum,146,'guide');
      return [g,sum?'Centre of pressure   '+s/sum+' mm':'No load. The centre of pressure is undefined.'];
    }]
  };
  document.querySelectorAll('.measurement').forEach(box=>{
    const section=box.dataset.section;
    const table=box.closest('.section')?.querySelector('table');
    if(!table)return;
    const names=[...table.querySelectorAll('thead th')].map(e=>e.textContent.trim());
    const rows=[...table.querySelectorAll('tbody tr')].map(t=>[...t.cells].map(c=>Number(c.textContent.trim())));
    if(!rows.length||names.length<2)return;
    const custom=special[section];
    const label=add(box,'label',{},custom?custom[0]:'Compare table values');
    const select=custom?null:add(label,'select',{'aria-label':'Column to display'});
    if(select)names.slice(1).forEach((n,j)=>add(select,'option',{value:j+1},n));
    const graph=add(box,'div',{'aria-hidden':'true'});
    const slider=add(box,'input',{type:'range','aria-label':custom?custom[0]:'Row in the table',min:custom?custom[1]:1,max:custom?custom[2]:rows.length,step:custom?custom[3]:1,value:custom?custom[4]:1});
    const result=add(box,'output',{'aria-live':'polite'});
    function draw(){
      const n=Number(slider.value);
      let g='',legend='';
      if(custom){
        [g,legend]=custom[5](n);
        legend=format(n)+'   ·   '+legend;
      } else {
        const col=Number(select.value),vals=rows.map(r=>r[col]).filter(Number.isFinite);
        const lo=Math.min(0,...vals),hi=Math.max(0,...vals),scale=hi-lo||1;
        const y=v=>183-148*(v-lo)/scale;
        g=line(68,y(0),450,y(0))+text(6,23,format(hi))+text(6,188,format(lo));
        rows.forEach((row,i)=>{
          const x=86+350*i/Math.max(1,rows.length-1);
          if(!Number.isFinite(row[col]))return;
          g+=line(x,y(0),x,y(row[col]),'guide')+base(x,y(row[col]),i===n-1?9:5,i===n-1?'focus':'base');
        });
        g+=text(75,210,'First row')+text(386,210,'Last row');
        legend=rows[n-1].map((v,j)=>names[j]+'  '+format(v)).join('   ·   ');
      }
      graph.innerHTML='<svg viewBox="0 0 480 221" role="presentation">'+g+'</svg>';
      result.textContent=legend;
    }
    slider.addEventListener('input',draw);
    if(select)select.addEventListener('change',draw);
    draw();
  });
  const tools=document.querySelector('.filtertools');
  if(tools){
    const search=add(tools,'input',{type:'search',placeholder:'Filter by package or method','aria-label':'Filter the tutorial index'});
    const summary=add(tools,'output',{'aria-live':'polite'});
    const groups=[...document.querySelectorAll('main [id^="sec-package-"]')];
    const update=()=>{
      let count=0;
      const terms=search.value.trim().toLowerCase().split(/\s+/);
      for(const group of groups){
        const pkg=group.querySelector('h2').textContent.toLowerCase();
        let hits=0;
        for(const item of group.querySelectorAll('li')){
          const title=pkg+' '+item.textContent.toLowerCase();
          item.hidden=!terms.every(t=>title.includes(t));
          if(!item.hidden)hits++;
        }
        group.hidden=hits===0;count+=hits;
      }
      summary.textContent=count+' '+(count===1?'tutorial':'tutorials');
    };
    search.addEventListener('input',update);update();
  }
})();
