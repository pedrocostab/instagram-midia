// foto de perfil: metade músculo, metade pele, com capacete de obra
let cap,nMar=-1;
function capacete(){cap=new T3.Group();const m=new T3.MeshStandardMaterial({color:'#FFA800',emissive:'#6b3d00',roughness:.4,envMapIntensity:.5,side:T3.DoubleSide});const s=new T3.Mesh(new T3.SphereGeometry(1,64,32,0,TAU,0,Math.PI*.5),m);s.scale.set(1,.92,1);cap.add(s);
 const ab=new T3.Mesh(new T3.CylinderGeometry(1.0,1.17,.09,72,1,true),m);ab.position.y=-.01;cap.add(ab);const bo=new T3.Mesh(new T3.TorusGeometry(1.17,.045,14,80),m);bo.rotation.x=Math.PI/2;bo.position.y=-.055;cap.add(bo);
 // aba da frente (x+)
 const sh=new T3.Shape();sh.absellipse(0,0,1.62,1.0,-1.25,1.25);const v=new T3.Mesh(new T3.ExtrudeGeometry(sh,{depth:.06,bevelEnabled:true,bevelSize:.03,bevelThickness:.03,curveSegments:40}),m);v.rotation.x=Math.PI/2;v.position.y=-.02;cap.add(v);
 for(const z of[-.36,0,.36]){const R=Math.sqrt(1-z*z),c=new T3.Mesh(new T3.TorusGeometry(R*.985,z?.05:.085,12,48,Math.PI*.86),m);c.rotation.z=Math.PI*.07;c.scale.y=.95;c.position.z=z;cap.add(c)}
 cap.traverse(o=>{o.castShadow=o.receiveShadow=true});sc.add(cap)}
window.foto=o=>{window.OLH=o.olh??.75;if(!cap)capacete();U.t.value=20;for(const c of sc.children)if(c.isMesh||c.isGroup||c.isPoints||c.isInstancedMesh)c.userData.v0??=c.visible;
 const manter=new Set([gC.m,...gA.map(g=>g.m),...gW.map(g=>g.m),vent,...ve,cap]);for(const c of sc.children)if(!c.isLight&&!manter.has(c)&&c!==sun.target)c.visible=false;
 sc.fog=null;sc.background=null;ren.setClearColor(0,0);
 const P={C:V(0,.86,0),A:V(0,-1,0),B:V(-1,0,0),a0:.62,a1:1.68,cu:1.1,chao:0,li:i=>(o.li||[])[i]||0,olha:V(...o.olha),olho:o.olho||1.25,tb:o.tb??.35,est:o.est||1,vt:1,...(o.P||{})};
 for(const a of['pele','camo','nerv','nprog','vas','cobre','pts','trava'])u[a].value=0;u.win.value.w=0;u.win2.value.w=0;u.pts.value=1;
 const d=V(...o.lado).normalize();u.sw.value.copy(V(...o.corte)).addScaledVector(d,30);u.pele.value=30/7.5;
 monta(P,o.t||3);const s=o.cs,c=spine(s),k=spine(s+.05).sub(spine(s-.05)).normalize();const fx=V(1,0,0).addScaledVector(k,-k.x).normalize(),z=new T3.Vector3().crossVectors(fx,k);const m=new T3.Matrix4().makeBasis(fx,k,z);cap.position.copy(c).add(V(...(o.cd||[0,0,0])));cap.quaternion.setFromRotationMatrix(m);cap.rotateZ(o.crz||0);cap.scale.setScalar(o.ce);
 sun.position.set(...(o.sol||[6,9,5]));sun.target.position.set(0,1,0);cam.aspect=1;cam.fov=o.z;cam.position.set(...o.cam);cam.lookAt(...o.alvo);cam.updateProjectionMatrix();ren.setSize(o.px,o.px,false);ren.render(sc,cam);return ren.domElement.toDataURL('image/png')};
