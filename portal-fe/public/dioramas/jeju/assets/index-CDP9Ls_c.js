(function(){const t=document.createElement("link").relList;if(t&&t.supports&&t.supports("modulepreload"))return;for(const s of document.querySelectorAll('link[rel="modulepreload"]'))n(s);new MutationObserver(s=>{for(const r of s)if(r.type==="childList")for(const o of r.addedNodes)o.tagName==="LINK"&&o.rel==="modulepreload"&&n(o)}).observe(document,{childList:!0,subtree:!0});function e(s){const r={};return s.integrity&&(r.integrity=s.integrity),s.referrerPolicy&&(r.referrerPolicy=s.referrerPolicy),s.crossOrigin==="use-credentials"?r.credentials="include":s.crossOrigin==="anonymous"?r.credentials="omit":r.credentials="same-origin",r}function n(s){if(s.ep)return;s.ep=!0;const r=e(s);fetch(s.href,r)}})();const B0="183",gi={ROTATE:0,DOLLY:1,PAN:2},Li={ROTATE:0,PAN:1,DOLLY_PAN:2,DOLLY_ROTATE:3},tu=0,dl=1,eu=2,pr=1,nu=2,lr=3,Oi=0,vn=1,Fe=2,xi=0,Ps=1,Oa=2,pl=3,ml=4,iu=5,Yi=100,su=101,ru=102,ou=103,au=104,lu=200,cu=201,hu=202,uu=203,za=204,Ba=205,fu=206,du=207,pu=208,mu=209,gu=210,xu=211,_u=212,vu=213,Mu=214,ka=0,Va=1,Ga=2,Ns=3,Ha=4,Wa=5,Xa=6,qa=7,Zc=0,yu=1,Su=2,Qn=0,Kc=1,Jc=2,$c=3,k0=4,Qc=5,th=6,eh=7,nh=300,Qi=301,Fs=302,jo=303,Zo=304,Bo=306,Ya=1e3,pi=1001,ja=1002,on=1003,bu=1004,Ur=1005,Ke=1006,Ko=1007,Ii=1008,Dn=1009,ih=1010,sh=1011,Sr=1012,V0=1013,ei=1014,Xn=1015,vi=1016,G0=1017,H0=1018,br=1020,rh=35902,oh=35899,ah=1021,lh=1022,bn=1023,Mi=1026,Ki=1027,ko=1028,W0=1029,Os=1030,X0=1031,q0=1033,go=33776,xo=33777,_o=33778,vo=33779,Za=35840,Ka=35841,Ja=35842,$a=35843,Qa=36196,t0=37492,e0=37496,n0=37488,i0=37489,s0=37490,r0=37491,o0=37808,a0=37809,l0=37810,c0=37811,h0=37812,u0=37813,f0=37814,d0=37815,p0=37816,m0=37817,g0=37818,x0=37819,_0=37820,v0=37821,M0=36492,y0=36494,S0=36495,b0=36283,w0=36284,E0=36285,T0=36286,wu=3200,ch=0,Eu=1,Di="",hn="srgb",zs="srgb-linear",To="linear",we="srgb",cs=7680,gl=519,Tu=512,Au=513,Cu=514,Y0=515,Ru=516,Pu=517,j0=518,Du=519,xl=35044,Lu=35048,_l="300 es",$n=2e3,wr=2001;function Iu(i){for(let t=i.length-1;t>=0;--t)if(i[t]>=65535)return!0;return!1}function Ao(i){return document.createElementNS("http://www.w3.org/1999/xhtml",i)}function Uu(){const i=Ao("canvas");return i.style.display="block",i}const vl={};function Ml(...i){const t="THREE."+i.shift();console.log(t,...i)}function hh(i){const t=i[0];if(typeof t=="string"&&t.startsWith("TSL:")){const e=i[1];e&&e.isStackTrace?i[0]+=" "+e.getLocation():i[1]='Stack trace not available. Enable "THREE.Node.captureStackTrace" to capture stack traces.'}return i}function le(...i){i=hh(i);const t="THREE."+i.shift();{const e=i[0];e&&e.isStackTrace?console.warn(e.getError(t)):console.warn(t,...i)}}function Me(...i){i=hh(i);const t="THREE."+i.shift();{const e=i[0];e&&e.isStackTrace?console.error(e.getError(t)):console.error(t,...i)}}function Co(...i){const t=i.join(" ");t in vl||(vl[t]=!0,le(...i))}function Nu(i,t,e){return new Promise(function(n,s){function r(){switch(i.clientWaitSync(t,i.SYNC_FLUSH_COMMANDS_BIT,0)){case i.WAIT_FAILED:s();break;case i.TIMEOUT_EXPIRED:setTimeout(r,e);break;default:n()}}setTimeout(r,e)})}const Fu={[ka]:Va,[Ga]:Xa,[Ha]:qa,[Ns]:Wa,[Va]:ka,[Xa]:Ga,[qa]:Ha,[Wa]:Ns};class es{addEventListener(t,e){this._listeners===void 0&&(this._listeners={});const n=this._listeners;n[t]===void 0&&(n[t]=[]),n[t].indexOf(e)===-1&&n[t].push(e)}hasEventListener(t,e){const n=this._listeners;return n===void 0?!1:n[t]!==void 0&&n[t].indexOf(e)!==-1}removeEventListener(t,e){const n=this._listeners;if(n===void 0)return;const s=n[t];if(s!==void 0){const r=s.indexOf(e);r!==-1&&s.splice(r,1)}}dispatchEvent(t){const e=this._listeners;if(e===void 0)return;const n=e[t.type];if(n!==void 0){t.target=this;const s=n.slice(0);for(let r=0,o=s.length;r<o;r++)s[r].call(this,t);t.target=null}}}const ln=["00","01","02","03","04","05","06","07","08","09","0a","0b","0c","0d","0e","0f","10","11","12","13","14","15","16","17","18","19","1a","1b","1c","1d","1e","1f","20","21","22","23","24","25","26","27","28","29","2a","2b","2c","2d","2e","2f","30","31","32","33","34","35","36","37","38","39","3a","3b","3c","3d","3e","3f","40","41","42","43","44","45","46","47","48","49","4a","4b","4c","4d","4e","4f","50","51","52","53","54","55","56","57","58","59","5a","5b","5c","5d","5e","5f","60","61","62","63","64","65","66","67","68","69","6a","6b","6c","6d","6e","6f","70","71","72","73","74","75","76","77","78","79","7a","7b","7c","7d","7e","7f","80","81","82","83","84","85","86","87","88","89","8a","8b","8c","8d","8e","8f","90","91","92","93","94","95","96","97","98","99","9a","9b","9c","9d","9e","9f","a0","a1","a2","a3","a4","a5","a6","a7","a8","a9","aa","ab","ac","ad","ae","af","b0","b1","b2","b3","b4","b5","b6","b7","b8","b9","ba","bb","bc","bd","be","bf","c0","c1","c2","c3","c4","c5","c6","c7","c8","c9","ca","cb","cc","cd","ce","cf","d0","d1","d2","d3","d4","d5","d6","d7","d8","d9","da","db","dc","dd","de","df","e0","e1","e2","e3","e4","e5","e6","e7","e8","e9","ea","eb","ec","ed","ee","ef","f0","f1","f2","f3","f4","f5","f6","f7","f8","f9","fa","fb","fc","fd","fe","ff"];let yl=1234567;const mr=Math.PI/180,Er=180/Math.PI;function ns(){const i=Math.random()*4294967295|0,t=Math.random()*4294967295|0,e=Math.random()*4294967295|0,n=Math.random()*4294967295|0;return(ln[i&255]+ln[i>>8&255]+ln[i>>16&255]+ln[i>>24&255]+"-"+ln[t&255]+ln[t>>8&255]+"-"+ln[t>>16&15|64]+ln[t>>24&255]+"-"+ln[e&63|128]+ln[e>>8&255]+"-"+ln[e>>16&255]+ln[e>>24&255]+ln[n&255]+ln[n>>8&255]+ln[n>>16&255]+ln[n>>24&255]).toLowerCase()}function me(i,t,e){return Math.max(t,Math.min(e,i))}function Z0(i,t){return(i%t+t)%t}function Ou(i,t,e,n,s){return n+(i-t)*(s-n)/(e-t)}function zu(i,t,e){return i!==t?(e-i)/(t-i):0}function gr(i,t,e){return(1-e)*i+e*t}function Bu(i,t,e,n){return gr(i,t,1-Math.exp(-e*n))}function ku(i,t=1){return t-Math.abs(Z0(i,t*2)-t)}function Vu(i,t,e){return i<=t?0:i>=e?1:(i=(i-t)/(e-t),i*i*(3-2*i))}function Gu(i,t,e){return i<=t?0:i>=e?1:(i=(i-t)/(e-t),i*i*i*(i*(i*6-15)+10))}function Hu(i,t){return i+Math.floor(Math.random()*(t-i+1))}function Wu(i,t){return i+Math.random()*(t-i)}function Xu(i){return i*(.5-Math.random())}function qu(i){i!==void 0&&(yl=i);let t=yl+=1831565813;return t=Math.imul(t^t>>>15,t|1),t^=t+Math.imul(t^t>>>7,t|61),((t^t>>>14)>>>0)/4294967296}function Yu(i){return i*mr}function ju(i){return i*Er}function Zu(i){return(i&i-1)===0&&i!==0}function Ku(i){return Math.pow(2,Math.ceil(Math.log(i)/Math.LN2))}function Ju(i){return Math.pow(2,Math.floor(Math.log(i)/Math.LN2))}function $u(i,t,e,n,s){const r=Math.cos,o=Math.sin,a=r(e/2),l=o(e/2),c=r((t+n)/2),h=o((t+n)/2),f=r((t-n)/2),u=o((t-n)/2),d=r((n-t)/2),g=o((n-t)/2);switch(s){case"XYX":i.set(a*h,l*f,l*u,a*c);break;case"YZY":i.set(l*u,a*h,l*f,a*c);break;case"ZXZ":i.set(l*f,l*u,a*h,a*c);break;case"XZX":i.set(a*h,l*g,l*d,a*c);break;case"YXY":i.set(l*d,a*h,l*g,a*c);break;case"ZYZ":i.set(l*g,l*d,a*h,a*c);break;default:le("MathUtils: .setQuaternionFromProperEuler() encountered an unknown order: "+s)}}function Ts(i,t){switch(t.constructor){case Float32Array:return i;case Uint32Array:return i/4294967295;case Uint16Array:return i/65535;case Uint8Array:return i/255;case Int32Array:return Math.max(i/2147483647,-1);case Int16Array:return Math.max(i/32767,-1);case Int8Array:return Math.max(i/127,-1);default:throw new Error("Invalid component type.")}}function pn(i,t){switch(t.constructor){case Float32Array:return i;case Uint32Array:return Math.round(i*4294967295);case Uint16Array:return Math.round(i*65535);case Uint8Array:return Math.round(i*255);case Int32Array:return Math.round(i*2147483647);case Int16Array:return Math.round(i*32767);case Int8Array:return Math.round(i*127);default:throw new Error("Invalid component type.")}}const ve={DEG2RAD:mr,RAD2DEG:Er,generateUUID:ns,clamp:me,euclideanModulo:Z0,mapLinear:Ou,inverseLerp:zu,lerp:gr,damp:Bu,pingpong:ku,smoothstep:Vu,smootherstep:Gu,randInt:Hu,randFloat:Wu,randFloatSpread:Xu,seededRandom:qu,degToRad:Yu,radToDeg:ju,isPowerOfTwo:Zu,ceilPowerOfTwo:Ku,floorPowerOfTwo:Ju,setQuaternionFromProperEuler:$u,normalize:pn,denormalize:Ts};class Tt{constructor(t=0,e=0){Tt.prototype.isVector2=!0,this.x=t,this.y=e}get width(){return this.x}set width(t){this.x=t}get height(){return this.y}set height(t){this.y=t}set(t,e){return this.x=t,this.y=e,this}setScalar(t){return this.x=t,this.y=t,this}setX(t){return this.x=t,this}setY(t){return this.y=t,this}setComponent(t,e){switch(t){case 0:this.x=e;break;case 1:this.y=e;break;default:throw new Error("index is out of range: "+t)}return this}getComponent(t){switch(t){case 0:return this.x;case 1:return this.y;default:throw new Error("index is out of range: "+t)}}clone(){return new this.constructor(this.x,this.y)}copy(t){return this.x=t.x,this.y=t.y,this}add(t){return this.x+=t.x,this.y+=t.y,this}addScalar(t){return this.x+=t,this.y+=t,this}addVectors(t,e){return this.x=t.x+e.x,this.y=t.y+e.y,this}addScaledVector(t,e){return this.x+=t.x*e,this.y+=t.y*e,this}sub(t){return this.x-=t.x,this.y-=t.y,this}subScalar(t){return this.x-=t,this.y-=t,this}subVectors(t,e){return this.x=t.x-e.x,this.y=t.y-e.y,this}multiply(t){return this.x*=t.x,this.y*=t.y,this}multiplyScalar(t){return this.x*=t,this.y*=t,this}divide(t){return this.x/=t.x,this.y/=t.y,this}divideScalar(t){return this.multiplyScalar(1/t)}applyMatrix3(t){const e=this.x,n=this.y,s=t.elements;return this.x=s[0]*e+s[3]*n+s[6],this.y=s[1]*e+s[4]*n+s[7],this}min(t){return this.x=Math.min(this.x,t.x),this.y=Math.min(this.y,t.y),this}max(t){return this.x=Math.max(this.x,t.x),this.y=Math.max(this.y,t.y),this}clamp(t,e){return this.x=me(this.x,t.x,e.x),this.y=me(this.y,t.y,e.y),this}clampScalar(t,e){return this.x=me(this.x,t,e),this.y=me(this.y,t,e),this}clampLength(t,e){const n=this.length();return this.divideScalar(n||1).multiplyScalar(me(n,t,e))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this}negate(){return this.x=-this.x,this.y=-this.y,this}dot(t){return this.x*t.x+this.y*t.y}cross(t){return this.x*t.y-this.y*t.x}lengthSq(){return this.x*this.x+this.y*this.y}length(){return Math.sqrt(this.x*this.x+this.y*this.y)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)}normalize(){return this.divideScalar(this.length()||1)}angle(){return Math.atan2(-this.y,-this.x)+Math.PI}angleTo(t){const e=Math.sqrt(this.lengthSq()*t.lengthSq());if(e===0)return Math.PI/2;const n=this.dot(t)/e;return Math.acos(me(n,-1,1))}distanceTo(t){return Math.sqrt(this.distanceToSquared(t))}distanceToSquared(t){const e=this.x-t.x,n=this.y-t.y;return e*e+n*n}manhattanDistanceTo(t){return Math.abs(this.x-t.x)+Math.abs(this.y-t.y)}setLength(t){return this.normalize().multiplyScalar(t)}lerp(t,e){return this.x+=(t.x-this.x)*e,this.y+=(t.y-this.y)*e,this}lerpVectors(t,e,n){return this.x=t.x+(e.x-t.x)*n,this.y=t.y+(e.y-t.y)*n,this}equals(t){return t.x===this.x&&t.y===this.y}fromArray(t,e=0){return this.x=t[e],this.y=t[e+1],this}toArray(t=[],e=0){return t[e]=this.x,t[e+1]=this.y,t}fromBufferAttribute(t,e){return this.x=t.getX(e),this.y=t.getY(e),this}rotateAround(t,e){const n=Math.cos(e),s=Math.sin(e),r=this.x-t.x,o=this.y-t.y;return this.x=r*n-o*s+t.x,this.y=r*s+o*n+t.y,this}random(){return this.x=Math.random(),this.y=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y}}class zn{constructor(t=0,e=0,n=0,s=1){this.isQuaternion=!0,this._x=t,this._y=e,this._z=n,this._w=s}static slerpFlat(t,e,n,s,r,o,a){let l=n[s+0],c=n[s+1],h=n[s+2],f=n[s+3],u=r[o+0],d=r[o+1],g=r[o+2],x=r[o+3];if(f!==x||l!==u||c!==d||h!==g){let p=l*u+c*d+h*g+f*x;p<0&&(u=-u,d=-d,g=-g,x=-x,p=-p);let m=1-a;if(p<.9995){const _=Math.acos(p),M=Math.sin(_);m=Math.sin(m*_)/M,a=Math.sin(a*_)/M,l=l*m+u*a,c=c*m+d*a,h=h*m+g*a,f=f*m+x*a}else{l=l*m+u*a,c=c*m+d*a,h=h*m+g*a,f=f*m+x*a;const _=1/Math.sqrt(l*l+c*c+h*h+f*f);l*=_,c*=_,h*=_,f*=_}}t[e]=l,t[e+1]=c,t[e+2]=h,t[e+3]=f}static multiplyQuaternionsFlat(t,e,n,s,r,o){const a=n[s],l=n[s+1],c=n[s+2],h=n[s+3],f=r[o],u=r[o+1],d=r[o+2],g=r[o+3];return t[e]=a*g+h*f+l*d-c*u,t[e+1]=l*g+h*u+c*f-a*d,t[e+2]=c*g+h*d+a*u-l*f,t[e+3]=h*g-a*f-l*u-c*d,t}get x(){return this._x}set x(t){this._x=t,this._onChangeCallback()}get y(){return this._y}set y(t){this._y=t,this._onChangeCallback()}get z(){return this._z}set z(t){this._z=t,this._onChangeCallback()}get w(){return this._w}set w(t){this._w=t,this._onChangeCallback()}set(t,e,n,s){return this._x=t,this._y=e,this._z=n,this._w=s,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._w)}copy(t){return this._x=t.x,this._y=t.y,this._z=t.z,this._w=t.w,this._onChangeCallback(),this}setFromEuler(t,e=!0){const n=t._x,s=t._y,r=t._z,o=t._order,a=Math.cos,l=Math.sin,c=a(n/2),h=a(s/2),f=a(r/2),u=l(n/2),d=l(s/2),g=l(r/2);switch(o){case"XYZ":this._x=u*h*f+c*d*g,this._y=c*d*f-u*h*g,this._z=c*h*g+u*d*f,this._w=c*h*f-u*d*g;break;case"YXZ":this._x=u*h*f+c*d*g,this._y=c*d*f-u*h*g,this._z=c*h*g-u*d*f,this._w=c*h*f+u*d*g;break;case"ZXY":this._x=u*h*f-c*d*g,this._y=c*d*f+u*h*g,this._z=c*h*g+u*d*f,this._w=c*h*f-u*d*g;break;case"ZYX":this._x=u*h*f-c*d*g,this._y=c*d*f+u*h*g,this._z=c*h*g-u*d*f,this._w=c*h*f+u*d*g;break;case"YZX":this._x=u*h*f+c*d*g,this._y=c*d*f+u*h*g,this._z=c*h*g-u*d*f,this._w=c*h*f-u*d*g;break;case"XZY":this._x=u*h*f-c*d*g,this._y=c*d*f-u*h*g,this._z=c*h*g+u*d*f,this._w=c*h*f+u*d*g;break;default:le("Quaternion: .setFromEuler() encountered an unknown order: "+o)}return e===!0&&this._onChangeCallback(),this}setFromAxisAngle(t,e){const n=e/2,s=Math.sin(n);return this._x=t.x*s,this._y=t.y*s,this._z=t.z*s,this._w=Math.cos(n),this._onChangeCallback(),this}setFromRotationMatrix(t){const e=t.elements,n=e[0],s=e[4],r=e[8],o=e[1],a=e[5],l=e[9],c=e[2],h=e[6],f=e[10],u=n+a+f;if(u>0){const d=.5/Math.sqrt(u+1);this._w=.25/d,this._x=(h-l)*d,this._y=(r-c)*d,this._z=(o-s)*d}else if(n>a&&n>f){const d=2*Math.sqrt(1+n-a-f);this._w=(h-l)/d,this._x=.25*d,this._y=(s+o)/d,this._z=(r+c)/d}else if(a>f){const d=2*Math.sqrt(1+a-n-f);this._w=(r-c)/d,this._x=(s+o)/d,this._y=.25*d,this._z=(l+h)/d}else{const d=2*Math.sqrt(1+f-n-a);this._w=(o-s)/d,this._x=(r+c)/d,this._y=(l+h)/d,this._z=.25*d}return this._onChangeCallback(),this}setFromUnitVectors(t,e){let n=t.dot(e)+1;return n<1e-8?(n=0,Math.abs(t.x)>Math.abs(t.z)?(this._x=-t.y,this._y=t.x,this._z=0,this._w=n):(this._x=0,this._y=-t.z,this._z=t.y,this._w=n)):(this._x=t.y*e.z-t.z*e.y,this._y=t.z*e.x-t.x*e.z,this._z=t.x*e.y-t.y*e.x,this._w=n),this.normalize()}angleTo(t){return 2*Math.acos(Math.abs(me(this.dot(t),-1,1)))}rotateTowards(t,e){const n=this.angleTo(t);if(n===0)return this;const s=Math.min(1,e/n);return this.slerp(t,s),this}identity(){return this.set(0,0,0,1)}invert(){return this.conjugate()}conjugate(){return this._x*=-1,this._y*=-1,this._z*=-1,this._onChangeCallback(),this}dot(t){return this._x*t._x+this._y*t._y+this._z*t._z+this._w*t._w}lengthSq(){return this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w}length(){return Math.sqrt(this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w)}normalize(){let t=this.length();return t===0?(this._x=0,this._y=0,this._z=0,this._w=1):(t=1/t,this._x=this._x*t,this._y=this._y*t,this._z=this._z*t,this._w=this._w*t),this._onChangeCallback(),this}multiply(t){return this.multiplyQuaternions(this,t)}premultiply(t){return this.multiplyQuaternions(t,this)}multiplyQuaternions(t,e){const n=t._x,s=t._y,r=t._z,o=t._w,a=e._x,l=e._y,c=e._z,h=e._w;return this._x=n*h+o*a+s*c-r*l,this._y=s*h+o*l+r*a-n*c,this._z=r*h+o*c+n*l-s*a,this._w=o*h-n*a-s*l-r*c,this._onChangeCallback(),this}slerp(t,e){let n=t._x,s=t._y,r=t._z,o=t._w,a=this.dot(t);a<0&&(n=-n,s=-s,r=-r,o=-o,a=-a);let l=1-e;if(a<.9995){const c=Math.acos(a),h=Math.sin(c);l=Math.sin(l*c)/h,e=Math.sin(e*c)/h,this._x=this._x*l+n*e,this._y=this._y*l+s*e,this._z=this._z*l+r*e,this._w=this._w*l+o*e,this._onChangeCallback()}else this._x=this._x*l+n*e,this._y=this._y*l+s*e,this._z=this._z*l+r*e,this._w=this._w*l+o*e,this.normalize();return this}slerpQuaternions(t,e,n){return this.copy(t).slerp(e,n)}random(){const t=2*Math.PI*Math.random(),e=2*Math.PI*Math.random(),n=Math.random(),s=Math.sqrt(1-n),r=Math.sqrt(n);return this.set(s*Math.sin(t),s*Math.cos(t),r*Math.sin(e),r*Math.cos(e))}equals(t){return t._x===this._x&&t._y===this._y&&t._z===this._z&&t._w===this._w}fromArray(t,e=0){return this._x=t[e],this._y=t[e+1],this._z=t[e+2],this._w=t[e+3],this._onChangeCallback(),this}toArray(t=[],e=0){return t[e]=this._x,t[e+1]=this._y,t[e+2]=this._z,t[e+3]=this._w,t}fromBufferAttribute(t,e){return this._x=t.getX(e),this._y=t.getY(e),this._z=t.getZ(e),this._w=t.getW(e),this._onChangeCallback(),this}toJSON(){return this.toArray()}_onChange(t){return this._onChangeCallback=t,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._w}}class O{constructor(t=0,e=0,n=0){O.prototype.isVector3=!0,this.x=t,this.y=e,this.z=n}set(t,e,n){return n===void 0&&(n=this.z),this.x=t,this.y=e,this.z=n,this}setScalar(t){return this.x=t,this.y=t,this.z=t,this}setX(t){return this.x=t,this}setY(t){return this.y=t,this}setZ(t){return this.z=t,this}setComponent(t,e){switch(t){case 0:this.x=e;break;case 1:this.y=e;break;case 2:this.z=e;break;default:throw new Error("index is out of range: "+t)}return this}getComponent(t){switch(t){case 0:return this.x;case 1:return this.y;case 2:return this.z;default:throw new Error("index is out of range: "+t)}}clone(){return new this.constructor(this.x,this.y,this.z)}copy(t){return this.x=t.x,this.y=t.y,this.z=t.z,this}add(t){return this.x+=t.x,this.y+=t.y,this.z+=t.z,this}addScalar(t){return this.x+=t,this.y+=t,this.z+=t,this}addVectors(t,e){return this.x=t.x+e.x,this.y=t.y+e.y,this.z=t.z+e.z,this}addScaledVector(t,e){return this.x+=t.x*e,this.y+=t.y*e,this.z+=t.z*e,this}sub(t){return this.x-=t.x,this.y-=t.y,this.z-=t.z,this}subScalar(t){return this.x-=t,this.y-=t,this.z-=t,this}subVectors(t,e){return this.x=t.x-e.x,this.y=t.y-e.y,this.z=t.z-e.z,this}multiply(t){return this.x*=t.x,this.y*=t.y,this.z*=t.z,this}multiplyScalar(t){return this.x*=t,this.y*=t,this.z*=t,this}multiplyVectors(t,e){return this.x=t.x*e.x,this.y=t.y*e.y,this.z=t.z*e.z,this}applyEuler(t){return this.applyQuaternion(Sl.setFromEuler(t))}applyAxisAngle(t,e){return this.applyQuaternion(Sl.setFromAxisAngle(t,e))}applyMatrix3(t){const e=this.x,n=this.y,s=this.z,r=t.elements;return this.x=r[0]*e+r[3]*n+r[6]*s,this.y=r[1]*e+r[4]*n+r[7]*s,this.z=r[2]*e+r[5]*n+r[8]*s,this}applyNormalMatrix(t){return this.applyMatrix3(t).normalize()}applyMatrix4(t){const e=this.x,n=this.y,s=this.z,r=t.elements,o=1/(r[3]*e+r[7]*n+r[11]*s+r[15]);return this.x=(r[0]*e+r[4]*n+r[8]*s+r[12])*o,this.y=(r[1]*e+r[5]*n+r[9]*s+r[13])*o,this.z=(r[2]*e+r[6]*n+r[10]*s+r[14])*o,this}applyQuaternion(t){const e=this.x,n=this.y,s=this.z,r=t.x,o=t.y,a=t.z,l=t.w,c=2*(o*s-a*n),h=2*(a*e-r*s),f=2*(r*n-o*e);return this.x=e+l*c+o*f-a*h,this.y=n+l*h+a*c-r*f,this.z=s+l*f+r*h-o*c,this}project(t){return this.applyMatrix4(t.matrixWorldInverse).applyMatrix4(t.projectionMatrix)}unproject(t){return this.applyMatrix4(t.projectionMatrixInverse).applyMatrix4(t.matrixWorld)}transformDirection(t){const e=this.x,n=this.y,s=this.z,r=t.elements;return this.x=r[0]*e+r[4]*n+r[8]*s,this.y=r[1]*e+r[5]*n+r[9]*s,this.z=r[2]*e+r[6]*n+r[10]*s,this.normalize()}divide(t){return this.x/=t.x,this.y/=t.y,this.z/=t.z,this}divideScalar(t){return this.multiplyScalar(1/t)}min(t){return this.x=Math.min(this.x,t.x),this.y=Math.min(this.y,t.y),this.z=Math.min(this.z,t.z),this}max(t){return this.x=Math.max(this.x,t.x),this.y=Math.max(this.y,t.y),this.z=Math.max(this.z,t.z),this}clamp(t,e){return this.x=me(this.x,t.x,e.x),this.y=me(this.y,t.y,e.y),this.z=me(this.z,t.z,e.z),this}clampScalar(t,e){return this.x=me(this.x,t,e),this.y=me(this.y,t,e),this.z=me(this.z,t,e),this}clampLength(t,e){const n=this.length();return this.divideScalar(n||1).multiplyScalar(me(n,t,e))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this}dot(t){return this.x*t.x+this.y*t.y+this.z*t.z}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)}normalize(){return this.divideScalar(this.length()||1)}setLength(t){return this.normalize().multiplyScalar(t)}lerp(t,e){return this.x+=(t.x-this.x)*e,this.y+=(t.y-this.y)*e,this.z+=(t.z-this.z)*e,this}lerpVectors(t,e,n){return this.x=t.x+(e.x-t.x)*n,this.y=t.y+(e.y-t.y)*n,this.z=t.z+(e.z-t.z)*n,this}cross(t){return this.crossVectors(this,t)}crossVectors(t,e){const n=t.x,s=t.y,r=t.z,o=e.x,a=e.y,l=e.z;return this.x=s*l-r*a,this.y=r*o-n*l,this.z=n*a-s*o,this}projectOnVector(t){const e=t.lengthSq();if(e===0)return this.set(0,0,0);const n=t.dot(this)/e;return this.copy(t).multiplyScalar(n)}projectOnPlane(t){return Jo.copy(this).projectOnVector(t),this.sub(Jo)}reflect(t){return this.sub(Jo.copy(t).multiplyScalar(2*this.dot(t)))}angleTo(t){const e=Math.sqrt(this.lengthSq()*t.lengthSq());if(e===0)return Math.PI/2;const n=this.dot(t)/e;return Math.acos(me(n,-1,1))}distanceTo(t){return Math.sqrt(this.distanceToSquared(t))}distanceToSquared(t){const e=this.x-t.x,n=this.y-t.y,s=this.z-t.z;return e*e+n*n+s*s}manhattanDistanceTo(t){return Math.abs(this.x-t.x)+Math.abs(this.y-t.y)+Math.abs(this.z-t.z)}setFromSpherical(t){return this.setFromSphericalCoords(t.radius,t.phi,t.theta)}setFromSphericalCoords(t,e,n){const s=Math.sin(e)*t;return this.x=s*Math.sin(n),this.y=Math.cos(e)*t,this.z=s*Math.cos(n),this}setFromCylindrical(t){return this.setFromCylindricalCoords(t.radius,t.theta,t.y)}setFromCylindricalCoords(t,e,n){return this.x=t*Math.sin(e),this.y=n,this.z=t*Math.cos(e),this}setFromMatrixPosition(t){const e=t.elements;return this.x=e[12],this.y=e[13],this.z=e[14],this}setFromMatrixScale(t){const e=this.setFromMatrixColumn(t,0).length(),n=this.setFromMatrixColumn(t,1).length(),s=this.setFromMatrixColumn(t,2).length();return this.x=e,this.y=n,this.z=s,this}setFromMatrixColumn(t,e){return this.fromArray(t.elements,e*4)}setFromMatrix3Column(t,e){return this.fromArray(t.elements,e*3)}setFromEuler(t){return this.x=t._x,this.y=t._y,this.z=t._z,this}setFromColor(t){return this.x=t.r,this.y=t.g,this.z=t.b,this}equals(t){return t.x===this.x&&t.y===this.y&&t.z===this.z}fromArray(t,e=0){return this.x=t[e],this.y=t[e+1],this.z=t[e+2],this}toArray(t=[],e=0){return t[e]=this.x,t[e+1]=this.y,t[e+2]=this.z,t}fromBufferAttribute(t,e){return this.x=t.getX(e),this.y=t.getY(e),this.z=t.getZ(e),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this}randomDirection(){const t=Math.random()*Math.PI*2,e=Math.random()*2-1,n=Math.sqrt(1-e*e);return this.x=n*Math.cos(t),this.y=e,this.z=n*Math.sin(t),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z}}const Jo=new O,Sl=new zn;class de{constructor(t,e,n,s,r,o,a,l,c){de.prototype.isMatrix3=!0,this.elements=[1,0,0,0,1,0,0,0,1],t!==void 0&&this.set(t,e,n,s,r,o,a,l,c)}set(t,e,n,s,r,o,a,l,c){const h=this.elements;return h[0]=t,h[1]=s,h[2]=a,h[3]=e,h[4]=r,h[5]=l,h[6]=n,h[7]=o,h[8]=c,this}identity(){return this.set(1,0,0,0,1,0,0,0,1),this}copy(t){const e=this.elements,n=t.elements;return e[0]=n[0],e[1]=n[1],e[2]=n[2],e[3]=n[3],e[4]=n[4],e[5]=n[5],e[6]=n[6],e[7]=n[7],e[8]=n[8],this}extractBasis(t,e,n){return t.setFromMatrix3Column(this,0),e.setFromMatrix3Column(this,1),n.setFromMatrix3Column(this,2),this}setFromMatrix4(t){const e=t.elements;return this.set(e[0],e[4],e[8],e[1],e[5],e[9],e[2],e[6],e[10]),this}multiply(t){return this.multiplyMatrices(this,t)}premultiply(t){return this.multiplyMatrices(t,this)}multiplyMatrices(t,e){const n=t.elements,s=e.elements,r=this.elements,o=n[0],a=n[3],l=n[6],c=n[1],h=n[4],f=n[7],u=n[2],d=n[5],g=n[8],x=s[0],p=s[3],m=s[6],_=s[1],M=s[4],y=s[7],T=s[2],A=s[5],C=s[8];return r[0]=o*x+a*_+l*T,r[3]=o*p+a*M+l*A,r[6]=o*m+a*y+l*C,r[1]=c*x+h*_+f*T,r[4]=c*p+h*M+f*A,r[7]=c*m+h*y+f*C,r[2]=u*x+d*_+g*T,r[5]=u*p+d*M+g*A,r[8]=u*m+d*y+g*C,this}multiplyScalar(t){const e=this.elements;return e[0]*=t,e[3]*=t,e[6]*=t,e[1]*=t,e[4]*=t,e[7]*=t,e[2]*=t,e[5]*=t,e[8]*=t,this}determinant(){const t=this.elements,e=t[0],n=t[1],s=t[2],r=t[3],o=t[4],a=t[5],l=t[6],c=t[7],h=t[8];return e*o*h-e*a*c-n*r*h+n*a*l+s*r*c-s*o*l}invert(){const t=this.elements,e=t[0],n=t[1],s=t[2],r=t[3],o=t[4],a=t[5],l=t[6],c=t[7],h=t[8],f=h*o-a*c,u=a*l-h*r,d=c*r-o*l,g=e*f+n*u+s*d;if(g===0)return this.set(0,0,0,0,0,0,0,0,0);const x=1/g;return t[0]=f*x,t[1]=(s*c-h*n)*x,t[2]=(a*n-s*o)*x,t[3]=u*x,t[4]=(h*e-s*l)*x,t[5]=(s*r-a*e)*x,t[6]=d*x,t[7]=(n*l-c*e)*x,t[8]=(o*e-n*r)*x,this}transpose(){let t;const e=this.elements;return t=e[1],e[1]=e[3],e[3]=t,t=e[2],e[2]=e[6],e[6]=t,t=e[5],e[5]=e[7],e[7]=t,this}getNormalMatrix(t){return this.setFromMatrix4(t).invert().transpose()}transposeIntoArray(t){const e=this.elements;return t[0]=e[0],t[1]=e[3],t[2]=e[6],t[3]=e[1],t[4]=e[4],t[5]=e[7],t[6]=e[2],t[7]=e[5],t[8]=e[8],this}setUvTransform(t,e,n,s,r,o,a){const l=Math.cos(r),c=Math.sin(r);return this.set(n*l,n*c,-n*(l*o+c*a)+o+t,-s*c,s*l,-s*(-c*o+l*a)+a+e,0,0,1),this}scale(t,e){return this.premultiply($o.makeScale(t,e)),this}rotate(t){return this.premultiply($o.makeRotation(-t)),this}translate(t,e){return this.premultiply($o.makeTranslation(t,e)),this}makeTranslation(t,e){return t.isVector2?this.set(1,0,t.x,0,1,t.y,0,0,1):this.set(1,0,t,0,1,e,0,0,1),this}makeRotation(t){const e=Math.cos(t),n=Math.sin(t);return this.set(e,-n,0,n,e,0,0,0,1),this}makeScale(t,e){return this.set(t,0,0,0,e,0,0,0,1),this}equals(t){const e=this.elements,n=t.elements;for(let s=0;s<9;s++)if(e[s]!==n[s])return!1;return!0}fromArray(t,e=0){for(let n=0;n<9;n++)this.elements[n]=t[n+e];return this}toArray(t=[],e=0){const n=this.elements;return t[e]=n[0],t[e+1]=n[1],t[e+2]=n[2],t[e+3]=n[3],t[e+4]=n[4],t[e+5]=n[5],t[e+6]=n[6],t[e+7]=n[7],t[e+8]=n[8],t}clone(){return new this.constructor().fromArray(this.elements)}}const $o=new de,bl=new de().set(.4123908,.3575843,.1804808,.212639,.7151687,.0721923,.0193308,.1191948,.9505322),wl=new de().set(3.2409699,-1.5373832,-.4986108,-.9692436,1.8759675,.0415551,.0556301,-.203977,1.0569715);function Qu(){const i={enabled:!0,workingColorSpace:zs,spaces:{},convert:function(s,r,o){return this.enabled===!1||r===o||!r||!o||(this.spaces[r].transfer===we&&(s.r=_i(s.r),s.g=_i(s.g),s.b=_i(s.b)),this.spaces[r].primaries!==this.spaces[o].primaries&&(s.applyMatrix3(this.spaces[r].toXYZ),s.applyMatrix3(this.spaces[o].fromXYZ)),this.spaces[o].transfer===we&&(s.r=Ds(s.r),s.g=Ds(s.g),s.b=Ds(s.b))),s},workingToColorSpace:function(s,r){return this.convert(s,this.workingColorSpace,r)},colorSpaceToWorking:function(s,r){return this.convert(s,r,this.workingColorSpace)},getPrimaries:function(s){return this.spaces[s].primaries},getTransfer:function(s){return s===Di?To:this.spaces[s].transfer},getToneMappingMode:function(s){return this.spaces[s].outputColorSpaceConfig.toneMappingMode||"standard"},getLuminanceCoefficients:function(s,r=this.workingColorSpace){return s.fromArray(this.spaces[r].luminanceCoefficients)},define:function(s){Object.assign(this.spaces,s)},_getMatrix:function(s,r,o){return s.copy(this.spaces[r].toXYZ).multiply(this.spaces[o].fromXYZ)},_getDrawingBufferColorSpace:function(s){return this.spaces[s].outputColorSpaceConfig.drawingBufferColorSpace},_getUnpackColorSpace:function(s=this.workingColorSpace){return this.spaces[s].workingColorSpaceConfig.unpackColorSpace},fromWorkingColorSpace:function(s,r){return Co("ColorManagement: .fromWorkingColorSpace() has been renamed to .workingToColorSpace()."),i.workingToColorSpace(s,r)},toWorkingColorSpace:function(s,r){return Co("ColorManagement: .toWorkingColorSpace() has been renamed to .colorSpaceToWorking()."),i.colorSpaceToWorking(s,r)}},t=[.64,.33,.3,.6,.15,.06],e=[.2126,.7152,.0722],n=[.3127,.329];return i.define({[zs]:{primaries:t,whitePoint:n,transfer:To,toXYZ:bl,fromXYZ:wl,luminanceCoefficients:e,workingColorSpaceConfig:{unpackColorSpace:hn},outputColorSpaceConfig:{drawingBufferColorSpace:hn}},[hn]:{primaries:t,whitePoint:n,transfer:we,toXYZ:bl,fromXYZ:wl,luminanceCoefficients:e,outputColorSpaceConfig:{drawingBufferColorSpace:hn}}}),i}const ye=Qu();function _i(i){return i<.04045?i*.0773993808:Math.pow(i*.9478672986+.0521327014,2.4)}function Ds(i){return i<.0031308?i*12.92:1.055*Math.pow(i,.41666)-.055}let hs;class tf{static getDataURL(t,e="image/png"){if(/^data:/i.test(t.src)||typeof HTMLCanvasElement>"u")return t.src;let n;if(t instanceof HTMLCanvasElement)n=t;else{hs===void 0&&(hs=Ao("canvas")),hs.width=t.width,hs.height=t.height;const s=hs.getContext("2d");t instanceof ImageData?s.putImageData(t,0,0):s.drawImage(t,0,0,t.width,t.height),n=hs}return n.toDataURL(e)}static sRGBToLinear(t){if(typeof HTMLImageElement<"u"&&t instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&t instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&t instanceof ImageBitmap){const e=Ao("canvas");e.width=t.width,e.height=t.height;const n=e.getContext("2d");n.drawImage(t,0,0,t.width,t.height);const s=n.getImageData(0,0,t.width,t.height),r=s.data;for(let o=0;o<r.length;o++)r[o]=_i(r[o]/255)*255;return n.putImageData(s,0,0),e}else if(t.data){const e=t.data.slice(0);for(let n=0;n<e.length;n++)e instanceof Uint8Array||e instanceof Uint8ClampedArray?e[n]=Math.floor(_i(e[n]/255)*255):e[n]=_i(e[n]);return{data:e,width:t.width,height:t.height}}else return le("ImageUtils.sRGBToLinear(): Unsupported image type. No color space conversion applied."),t}}let ef=0;class K0{constructor(t=null){this.isSource=!0,Object.defineProperty(this,"id",{value:ef++}),this.uuid=ns(),this.data=t,this.dataReady=!0,this.version=0}getSize(t){const e=this.data;return typeof HTMLVideoElement<"u"&&e instanceof HTMLVideoElement?t.set(e.videoWidth,e.videoHeight,0):typeof VideoFrame<"u"&&e instanceof VideoFrame?t.set(e.displayHeight,e.displayWidth,0):e!==null?t.set(e.width,e.height,e.depth||0):t.set(0,0,0),t}set needsUpdate(t){t===!0&&this.version++}toJSON(t){const e=t===void 0||typeof t=="string";if(!e&&t.images[this.uuid]!==void 0)return t.images[this.uuid];const n={uuid:this.uuid,url:""},s=this.data;if(s!==null){let r;if(Array.isArray(s)){r=[];for(let o=0,a=s.length;o<a;o++)s[o].isDataTexture?r.push(Qo(s[o].image)):r.push(Qo(s[o]))}else r=Qo(s);n.url=r}return e||(t.images[this.uuid]=n),n}}function Qo(i){return typeof HTMLImageElement<"u"&&i instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&i instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&i instanceof ImageBitmap?tf.getDataURL(i):i.data?{data:Array.from(i.data),width:i.width,height:i.height,type:i.data.constructor.name}:(le("Texture: Unable to serialize Texture."),{})}let nf=0;const ta=new O;class un extends es{constructor(t=un.DEFAULT_IMAGE,e=un.DEFAULT_MAPPING,n=pi,s=pi,r=Ke,o=Ii,a=bn,l=Dn,c=un.DEFAULT_ANISOTROPY,h=Di){super(),this.isTexture=!0,Object.defineProperty(this,"id",{value:nf++}),this.uuid=ns(),this.name="",this.source=new K0(t),this.mipmaps=[],this.mapping=e,this.channel=0,this.wrapS=n,this.wrapT=s,this.magFilter=r,this.minFilter=o,this.anisotropy=c,this.format=a,this.internalFormat=null,this.type=l,this.offset=new Tt(0,0),this.repeat=new Tt(1,1),this.center=new Tt(0,0),this.rotation=0,this.matrixAutoUpdate=!0,this.matrix=new de,this.generateMipmaps=!0,this.premultiplyAlpha=!1,this.flipY=!0,this.unpackAlignment=4,this.colorSpace=h,this.userData={},this.updateRanges=[],this.version=0,this.onUpdate=null,this.renderTarget=null,this.isRenderTargetTexture=!1,this.isArrayTexture=!!(t&&t.depth&&t.depth>1),this.pmremVersion=0}get width(){return this.source.getSize(ta).x}get height(){return this.source.getSize(ta).y}get depth(){return this.source.getSize(ta).z}get image(){return this.source.data}set image(t=null){this.source.data=t}updateMatrix(){this.matrix.setUvTransform(this.offset.x,this.offset.y,this.repeat.x,this.repeat.y,this.rotation,this.center.x,this.center.y)}addUpdateRange(t,e){this.updateRanges.push({start:t,count:e})}clearUpdateRanges(){this.updateRanges.length=0}clone(){return new this.constructor().copy(this)}copy(t){return this.name=t.name,this.source=t.source,this.mipmaps=t.mipmaps.slice(0),this.mapping=t.mapping,this.channel=t.channel,this.wrapS=t.wrapS,this.wrapT=t.wrapT,this.magFilter=t.magFilter,this.minFilter=t.minFilter,this.anisotropy=t.anisotropy,this.format=t.format,this.internalFormat=t.internalFormat,this.type=t.type,this.offset.copy(t.offset),this.repeat.copy(t.repeat),this.center.copy(t.center),this.rotation=t.rotation,this.matrixAutoUpdate=t.matrixAutoUpdate,this.matrix.copy(t.matrix),this.generateMipmaps=t.generateMipmaps,this.premultiplyAlpha=t.premultiplyAlpha,this.flipY=t.flipY,this.unpackAlignment=t.unpackAlignment,this.colorSpace=t.colorSpace,this.renderTarget=t.renderTarget,this.isRenderTargetTexture=t.isRenderTargetTexture,this.isArrayTexture=t.isArrayTexture,this.userData=JSON.parse(JSON.stringify(t.userData)),this.needsUpdate=!0,this}setValues(t){for(const e in t){const n=t[e];if(n===void 0){le(`Texture.setValues(): parameter '${e}' has value of undefined.`);continue}const s=this[e];if(s===void 0){le(`Texture.setValues(): property '${e}' does not exist.`);continue}s&&n&&s.isVector2&&n.isVector2||s&&n&&s.isVector3&&n.isVector3||s&&n&&s.isMatrix3&&n.isMatrix3?s.copy(n):this[e]=n}}toJSON(t){const e=t===void 0||typeof t=="string";if(!e&&t.textures[this.uuid]!==void 0)return t.textures[this.uuid];const n={metadata:{version:4.7,type:"Texture",generator:"Texture.toJSON"},uuid:this.uuid,name:this.name,image:this.source.toJSON(t).uuid,mapping:this.mapping,channel:this.channel,repeat:[this.repeat.x,this.repeat.y],offset:[this.offset.x,this.offset.y],center:[this.center.x,this.center.y],rotation:this.rotation,wrap:[this.wrapS,this.wrapT],format:this.format,internalFormat:this.internalFormat,type:this.type,colorSpace:this.colorSpace,minFilter:this.minFilter,magFilter:this.magFilter,anisotropy:this.anisotropy,flipY:this.flipY,generateMipmaps:this.generateMipmaps,premultiplyAlpha:this.premultiplyAlpha,unpackAlignment:this.unpackAlignment};return Object.keys(this.userData).length>0&&(n.userData=this.userData),e||(t.textures[this.uuid]=n),n}dispose(){this.dispatchEvent({type:"dispose"})}transformUv(t){if(this.mapping!==nh)return t;if(t.applyMatrix3(this.matrix),t.x<0||t.x>1)switch(this.wrapS){case Ya:t.x=t.x-Math.floor(t.x);break;case pi:t.x=t.x<0?0:1;break;case ja:Math.abs(Math.floor(t.x)%2)===1?t.x=Math.ceil(t.x)-t.x:t.x=t.x-Math.floor(t.x);break}if(t.y<0||t.y>1)switch(this.wrapT){case Ya:t.y=t.y-Math.floor(t.y);break;case pi:t.y=t.y<0?0:1;break;case ja:Math.abs(Math.floor(t.y)%2)===1?t.y=Math.ceil(t.y)-t.y:t.y=t.y-Math.floor(t.y);break}return this.flipY&&(t.y=1-t.y),t}set needsUpdate(t){t===!0&&(this.version++,this.source.needsUpdate=!0)}set needsPMREMUpdate(t){t===!0&&this.pmremVersion++}}un.DEFAULT_IMAGE=null;un.DEFAULT_MAPPING=nh;un.DEFAULT_ANISOTROPY=1;class Be{constructor(t=0,e=0,n=0,s=1){Be.prototype.isVector4=!0,this.x=t,this.y=e,this.z=n,this.w=s}get width(){return this.z}set width(t){this.z=t}get height(){return this.w}set height(t){this.w=t}set(t,e,n,s){return this.x=t,this.y=e,this.z=n,this.w=s,this}setScalar(t){return this.x=t,this.y=t,this.z=t,this.w=t,this}setX(t){return this.x=t,this}setY(t){return this.y=t,this}setZ(t){return this.z=t,this}setW(t){return this.w=t,this}setComponent(t,e){switch(t){case 0:this.x=e;break;case 1:this.y=e;break;case 2:this.z=e;break;case 3:this.w=e;break;default:throw new Error("index is out of range: "+t)}return this}getComponent(t){switch(t){case 0:return this.x;case 1:return this.y;case 2:return this.z;case 3:return this.w;default:throw new Error("index is out of range: "+t)}}clone(){return new this.constructor(this.x,this.y,this.z,this.w)}copy(t){return this.x=t.x,this.y=t.y,this.z=t.z,this.w=t.w!==void 0?t.w:1,this}add(t){return this.x+=t.x,this.y+=t.y,this.z+=t.z,this.w+=t.w,this}addScalar(t){return this.x+=t,this.y+=t,this.z+=t,this.w+=t,this}addVectors(t,e){return this.x=t.x+e.x,this.y=t.y+e.y,this.z=t.z+e.z,this.w=t.w+e.w,this}addScaledVector(t,e){return this.x+=t.x*e,this.y+=t.y*e,this.z+=t.z*e,this.w+=t.w*e,this}sub(t){return this.x-=t.x,this.y-=t.y,this.z-=t.z,this.w-=t.w,this}subScalar(t){return this.x-=t,this.y-=t,this.z-=t,this.w-=t,this}subVectors(t,e){return this.x=t.x-e.x,this.y=t.y-e.y,this.z=t.z-e.z,this.w=t.w-e.w,this}multiply(t){return this.x*=t.x,this.y*=t.y,this.z*=t.z,this.w*=t.w,this}multiplyScalar(t){return this.x*=t,this.y*=t,this.z*=t,this.w*=t,this}applyMatrix4(t){const e=this.x,n=this.y,s=this.z,r=this.w,o=t.elements;return this.x=o[0]*e+o[4]*n+o[8]*s+o[12]*r,this.y=o[1]*e+o[5]*n+o[9]*s+o[13]*r,this.z=o[2]*e+o[6]*n+o[10]*s+o[14]*r,this.w=o[3]*e+o[7]*n+o[11]*s+o[15]*r,this}divide(t){return this.x/=t.x,this.y/=t.y,this.z/=t.z,this.w/=t.w,this}divideScalar(t){return this.multiplyScalar(1/t)}setAxisAngleFromQuaternion(t){this.w=2*Math.acos(t.w);const e=Math.sqrt(1-t.w*t.w);return e<1e-4?(this.x=1,this.y=0,this.z=0):(this.x=t.x/e,this.y=t.y/e,this.z=t.z/e),this}setAxisAngleFromRotationMatrix(t){let e,n,s,r;const l=t.elements,c=l[0],h=l[4],f=l[8],u=l[1],d=l[5],g=l[9],x=l[2],p=l[6],m=l[10];if(Math.abs(h-u)<.01&&Math.abs(f-x)<.01&&Math.abs(g-p)<.01){if(Math.abs(h+u)<.1&&Math.abs(f+x)<.1&&Math.abs(g+p)<.1&&Math.abs(c+d+m-3)<.1)return this.set(1,0,0,0),this;e=Math.PI;const M=(c+1)/2,y=(d+1)/2,T=(m+1)/2,A=(h+u)/4,C=(f+x)/4,v=(g+p)/4;return M>y&&M>T?M<.01?(n=0,s=.707106781,r=.707106781):(n=Math.sqrt(M),s=A/n,r=C/n):y>T?y<.01?(n=.707106781,s=0,r=.707106781):(s=Math.sqrt(y),n=A/s,r=v/s):T<.01?(n=.707106781,s=.707106781,r=0):(r=Math.sqrt(T),n=C/r,s=v/r),this.set(n,s,r,e),this}let _=Math.sqrt((p-g)*(p-g)+(f-x)*(f-x)+(u-h)*(u-h));return Math.abs(_)<.001&&(_=1),this.x=(p-g)/_,this.y=(f-x)/_,this.z=(u-h)/_,this.w=Math.acos((c+d+m-1)/2),this}setFromMatrixPosition(t){const e=t.elements;return this.x=e[12],this.y=e[13],this.z=e[14],this.w=e[15],this}min(t){return this.x=Math.min(this.x,t.x),this.y=Math.min(this.y,t.y),this.z=Math.min(this.z,t.z),this.w=Math.min(this.w,t.w),this}max(t){return this.x=Math.max(this.x,t.x),this.y=Math.max(this.y,t.y),this.z=Math.max(this.z,t.z),this.w=Math.max(this.w,t.w),this}clamp(t,e){return this.x=me(this.x,t.x,e.x),this.y=me(this.y,t.y,e.y),this.z=me(this.z,t.z,e.z),this.w=me(this.w,t.w,e.w),this}clampScalar(t,e){return this.x=me(this.x,t,e),this.y=me(this.y,t,e),this.z=me(this.z,t,e),this.w=me(this.w,t,e),this}clampLength(t,e){const n=this.length();return this.divideScalar(n||1).multiplyScalar(me(n,t,e))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this.w=Math.floor(this.w),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this.w=Math.ceil(this.w),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this.w=Math.round(this.w),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this.w=Math.trunc(this.w),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this.w=-this.w,this}dot(t){return this.x*t.x+this.y*t.y+this.z*t.z+this.w*t.w}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)+Math.abs(this.w)}normalize(){return this.divideScalar(this.length()||1)}setLength(t){return this.normalize().multiplyScalar(t)}lerp(t,e){return this.x+=(t.x-this.x)*e,this.y+=(t.y-this.y)*e,this.z+=(t.z-this.z)*e,this.w+=(t.w-this.w)*e,this}lerpVectors(t,e,n){return this.x=t.x+(e.x-t.x)*n,this.y=t.y+(e.y-t.y)*n,this.z=t.z+(e.z-t.z)*n,this.w=t.w+(e.w-t.w)*n,this}equals(t){return t.x===this.x&&t.y===this.y&&t.z===this.z&&t.w===this.w}fromArray(t,e=0){return this.x=t[e],this.y=t[e+1],this.z=t[e+2],this.w=t[e+3],this}toArray(t=[],e=0){return t[e]=this.x,t[e+1]=this.y,t[e+2]=this.z,t[e+3]=this.w,t}fromBufferAttribute(t,e){return this.x=t.getX(e),this.y=t.getY(e),this.z=t.getZ(e),this.w=t.getW(e),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this.w=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z,yield this.w}}class sf extends es{constructor(t=1,e=1,n={}){super(),n=Object.assign({generateMipmaps:!1,internalFormat:null,minFilter:Ke,depthBuffer:!0,stencilBuffer:!1,resolveDepthBuffer:!0,resolveStencilBuffer:!0,depthTexture:null,samples:0,count:1,depth:1,multiview:!1},n),this.isRenderTarget=!0,this.width=t,this.height=e,this.depth=n.depth,this.scissor=new Be(0,0,t,e),this.scissorTest=!1,this.viewport=new Be(0,0,t,e),this.textures=[];const s={width:t,height:e,depth:n.depth},r=new un(s),o=n.count;for(let a=0;a<o;a++)this.textures[a]=r.clone(),this.textures[a].isRenderTargetTexture=!0,this.textures[a].renderTarget=this;this._setTextureOptions(n),this.depthBuffer=n.depthBuffer,this.stencilBuffer=n.stencilBuffer,this.resolveDepthBuffer=n.resolveDepthBuffer,this.resolveStencilBuffer=n.resolveStencilBuffer,this._depthTexture=null,this.depthTexture=n.depthTexture,this.samples=n.samples,this.multiview=n.multiview}_setTextureOptions(t={}){const e={minFilter:Ke,generateMipmaps:!1,flipY:!1,internalFormat:null};t.mapping!==void 0&&(e.mapping=t.mapping),t.wrapS!==void 0&&(e.wrapS=t.wrapS),t.wrapT!==void 0&&(e.wrapT=t.wrapT),t.wrapR!==void 0&&(e.wrapR=t.wrapR),t.magFilter!==void 0&&(e.magFilter=t.magFilter),t.minFilter!==void 0&&(e.minFilter=t.minFilter),t.format!==void 0&&(e.format=t.format),t.type!==void 0&&(e.type=t.type),t.anisotropy!==void 0&&(e.anisotropy=t.anisotropy),t.colorSpace!==void 0&&(e.colorSpace=t.colorSpace),t.flipY!==void 0&&(e.flipY=t.flipY),t.generateMipmaps!==void 0&&(e.generateMipmaps=t.generateMipmaps),t.internalFormat!==void 0&&(e.internalFormat=t.internalFormat);for(let n=0;n<this.textures.length;n++)this.textures[n].setValues(e)}get texture(){return this.textures[0]}set texture(t){this.textures[0]=t}set depthTexture(t){this._depthTexture!==null&&(this._depthTexture.renderTarget=null),t!==null&&(t.renderTarget=this),this._depthTexture=t}get depthTexture(){return this._depthTexture}setSize(t,e,n=1){if(this.width!==t||this.height!==e||this.depth!==n){this.width=t,this.height=e,this.depth=n;for(let s=0,r=this.textures.length;s<r;s++)this.textures[s].image.width=t,this.textures[s].image.height=e,this.textures[s].image.depth=n,this.textures[s].isData3DTexture!==!0&&(this.textures[s].isArrayTexture=this.textures[s].image.depth>1);this.dispose()}this.viewport.set(0,0,t,e),this.scissor.set(0,0,t,e)}clone(){return new this.constructor().copy(this)}copy(t){this.width=t.width,this.height=t.height,this.depth=t.depth,this.scissor.copy(t.scissor),this.scissorTest=t.scissorTest,this.viewport.copy(t.viewport),this.textures.length=0;for(let e=0,n=t.textures.length;e<n;e++){this.textures[e]=t.textures[e].clone(),this.textures[e].isRenderTargetTexture=!0,this.textures[e].renderTarget=this;const s=Object.assign({},t.textures[e].image);this.textures[e].source=new K0(s)}return this.depthBuffer=t.depthBuffer,this.stencilBuffer=t.stencilBuffer,this.resolveDepthBuffer=t.resolveDepthBuffer,this.resolveStencilBuffer=t.resolveStencilBuffer,t.depthTexture!==null&&(this.depthTexture=t.depthTexture.clone()),this.samples=t.samples,this}dispose(){this.dispatchEvent({type:"dispose"})}}class ti extends sf{constructor(t=1,e=1,n={}){super(t,e,n),this.isWebGLRenderTarget=!0}}class uh extends un{constructor(t=null,e=1,n=1,s=1){super(null),this.isDataArrayTexture=!0,this.image={data:t,width:e,height:n,depth:s},this.magFilter=on,this.minFilter=on,this.wrapR=pi,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1,this.layerUpdates=new Set}addLayerUpdate(t){this.layerUpdates.add(t)}clearLayerUpdates(){this.layerUpdates.clear()}}class rf extends un{constructor(t=null,e=1,n=1,s=1){super(null),this.isData3DTexture=!0,this.image={data:t,width:e,height:n,depth:s},this.magFilter=on,this.minFilter=on,this.wrapR=pi,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}}class Ee{constructor(t,e,n,s,r,o,a,l,c,h,f,u,d,g,x,p){Ee.prototype.isMatrix4=!0,this.elements=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],t!==void 0&&this.set(t,e,n,s,r,o,a,l,c,h,f,u,d,g,x,p)}set(t,e,n,s,r,o,a,l,c,h,f,u,d,g,x,p){const m=this.elements;return m[0]=t,m[4]=e,m[8]=n,m[12]=s,m[1]=r,m[5]=o,m[9]=a,m[13]=l,m[2]=c,m[6]=h,m[10]=f,m[14]=u,m[3]=d,m[7]=g,m[11]=x,m[15]=p,this}identity(){return this.set(1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1),this}clone(){return new Ee().fromArray(this.elements)}copy(t){const e=this.elements,n=t.elements;return e[0]=n[0],e[1]=n[1],e[2]=n[2],e[3]=n[3],e[4]=n[4],e[5]=n[5],e[6]=n[6],e[7]=n[7],e[8]=n[8],e[9]=n[9],e[10]=n[10],e[11]=n[11],e[12]=n[12],e[13]=n[13],e[14]=n[14],e[15]=n[15],this}copyPosition(t){const e=this.elements,n=t.elements;return e[12]=n[12],e[13]=n[13],e[14]=n[14],this}setFromMatrix3(t){const e=t.elements;return this.set(e[0],e[3],e[6],0,e[1],e[4],e[7],0,e[2],e[5],e[8],0,0,0,0,1),this}extractBasis(t,e,n){return this.determinant()===0?(t.set(1,0,0),e.set(0,1,0),n.set(0,0,1),this):(t.setFromMatrixColumn(this,0),e.setFromMatrixColumn(this,1),n.setFromMatrixColumn(this,2),this)}makeBasis(t,e,n){return this.set(t.x,e.x,n.x,0,t.y,e.y,n.y,0,t.z,e.z,n.z,0,0,0,0,1),this}extractRotation(t){if(t.determinant()===0)return this.identity();const e=this.elements,n=t.elements,s=1/us.setFromMatrixColumn(t,0).length(),r=1/us.setFromMatrixColumn(t,1).length(),o=1/us.setFromMatrixColumn(t,2).length();return e[0]=n[0]*s,e[1]=n[1]*s,e[2]=n[2]*s,e[3]=0,e[4]=n[4]*r,e[5]=n[5]*r,e[6]=n[6]*r,e[7]=0,e[8]=n[8]*o,e[9]=n[9]*o,e[10]=n[10]*o,e[11]=0,e[12]=0,e[13]=0,e[14]=0,e[15]=1,this}makeRotationFromEuler(t){const e=this.elements,n=t.x,s=t.y,r=t.z,o=Math.cos(n),a=Math.sin(n),l=Math.cos(s),c=Math.sin(s),h=Math.cos(r),f=Math.sin(r);if(t.order==="XYZ"){const u=o*h,d=o*f,g=a*h,x=a*f;e[0]=l*h,e[4]=-l*f,e[8]=c,e[1]=d+g*c,e[5]=u-x*c,e[9]=-a*l,e[2]=x-u*c,e[6]=g+d*c,e[10]=o*l}else if(t.order==="YXZ"){const u=l*h,d=l*f,g=c*h,x=c*f;e[0]=u+x*a,e[4]=g*a-d,e[8]=o*c,e[1]=o*f,e[5]=o*h,e[9]=-a,e[2]=d*a-g,e[6]=x+u*a,e[10]=o*l}else if(t.order==="ZXY"){const u=l*h,d=l*f,g=c*h,x=c*f;e[0]=u-x*a,e[4]=-o*f,e[8]=g+d*a,e[1]=d+g*a,e[5]=o*h,e[9]=x-u*a,e[2]=-o*c,e[6]=a,e[10]=o*l}else if(t.order==="ZYX"){const u=o*h,d=o*f,g=a*h,x=a*f;e[0]=l*h,e[4]=g*c-d,e[8]=u*c+x,e[1]=l*f,e[5]=x*c+u,e[9]=d*c-g,e[2]=-c,e[6]=a*l,e[10]=o*l}else if(t.order==="YZX"){const u=o*l,d=o*c,g=a*l,x=a*c;e[0]=l*h,e[4]=x-u*f,e[8]=g*f+d,e[1]=f,e[5]=o*h,e[9]=-a*h,e[2]=-c*h,e[6]=d*f+g,e[10]=u-x*f}else if(t.order==="XZY"){const u=o*l,d=o*c,g=a*l,x=a*c;e[0]=l*h,e[4]=-f,e[8]=c*h,e[1]=u*f+x,e[5]=o*h,e[9]=d*f-g,e[2]=g*f-d,e[6]=a*h,e[10]=x*f+u}return e[3]=0,e[7]=0,e[11]=0,e[12]=0,e[13]=0,e[14]=0,e[15]=1,this}makeRotationFromQuaternion(t){return this.compose(of,t,af)}lookAt(t,e,n){const s=this.elements;return An.subVectors(t,e),An.lengthSq()===0&&(An.z=1),An.normalize(),bi.crossVectors(n,An),bi.lengthSq()===0&&(Math.abs(n.z)===1?An.x+=1e-4:An.z+=1e-4,An.normalize(),bi.crossVectors(n,An)),bi.normalize(),Nr.crossVectors(An,bi),s[0]=bi.x,s[4]=Nr.x,s[8]=An.x,s[1]=bi.y,s[5]=Nr.y,s[9]=An.y,s[2]=bi.z,s[6]=Nr.z,s[10]=An.z,this}multiply(t){return this.multiplyMatrices(this,t)}premultiply(t){return this.multiplyMatrices(t,this)}multiplyMatrices(t,e){const n=t.elements,s=e.elements,r=this.elements,o=n[0],a=n[4],l=n[8],c=n[12],h=n[1],f=n[5],u=n[9],d=n[13],g=n[2],x=n[6],p=n[10],m=n[14],_=n[3],M=n[7],y=n[11],T=n[15],A=s[0],C=s[4],v=s[8],b=s[12],F=s[1],P=s[5],D=s[9],k=s[13],V=s[2],N=s[6],I=s[10],U=s[14],W=s[3],K=s[7],j=s[11],ut=s[15];return r[0]=o*A+a*F+l*V+c*W,r[4]=o*C+a*P+l*N+c*K,r[8]=o*v+a*D+l*I+c*j,r[12]=o*b+a*k+l*U+c*ut,r[1]=h*A+f*F+u*V+d*W,r[5]=h*C+f*P+u*N+d*K,r[9]=h*v+f*D+u*I+d*j,r[13]=h*b+f*k+u*U+d*ut,r[2]=g*A+x*F+p*V+m*W,r[6]=g*C+x*P+p*N+m*K,r[10]=g*v+x*D+p*I+m*j,r[14]=g*b+x*k+p*U+m*ut,r[3]=_*A+M*F+y*V+T*W,r[7]=_*C+M*P+y*N+T*K,r[11]=_*v+M*D+y*I+T*j,r[15]=_*b+M*k+y*U+T*ut,this}multiplyScalar(t){const e=this.elements;return e[0]*=t,e[4]*=t,e[8]*=t,e[12]*=t,e[1]*=t,e[5]*=t,e[9]*=t,e[13]*=t,e[2]*=t,e[6]*=t,e[10]*=t,e[14]*=t,e[3]*=t,e[7]*=t,e[11]*=t,e[15]*=t,this}determinant(){const t=this.elements,e=t[0],n=t[4],s=t[8],r=t[12],o=t[1],a=t[5],l=t[9],c=t[13],h=t[2],f=t[6],u=t[10],d=t[14],g=t[3],x=t[7],p=t[11],m=t[15],_=l*d-c*u,M=a*d-c*f,y=a*u-l*f,T=o*d-c*h,A=o*u-l*h,C=o*f-a*h;return e*(x*_-p*M+m*y)-n*(g*_-p*T+m*A)+s*(g*M-x*T+m*C)-r*(g*y-x*A+p*C)}transpose(){const t=this.elements;let e;return e=t[1],t[1]=t[4],t[4]=e,e=t[2],t[2]=t[8],t[8]=e,e=t[6],t[6]=t[9],t[9]=e,e=t[3],t[3]=t[12],t[12]=e,e=t[7],t[7]=t[13],t[13]=e,e=t[11],t[11]=t[14],t[14]=e,this}setPosition(t,e,n){const s=this.elements;return t.isVector3?(s[12]=t.x,s[13]=t.y,s[14]=t.z):(s[12]=t,s[13]=e,s[14]=n),this}invert(){const t=this.elements,e=t[0],n=t[1],s=t[2],r=t[3],o=t[4],a=t[5],l=t[6],c=t[7],h=t[8],f=t[9],u=t[10],d=t[11],g=t[12],x=t[13],p=t[14],m=t[15],_=e*a-n*o,M=e*l-s*o,y=e*c-r*o,T=n*l-s*a,A=n*c-r*a,C=s*c-r*l,v=h*x-f*g,b=h*p-u*g,F=h*m-d*g,P=f*p-u*x,D=f*m-d*x,k=u*m-d*p,V=_*k-M*D+y*P+T*F-A*b+C*v;if(V===0)return this.set(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);const N=1/V;return t[0]=(a*k-l*D+c*P)*N,t[1]=(s*D-n*k-r*P)*N,t[2]=(x*C-p*A+m*T)*N,t[3]=(u*A-f*C-d*T)*N,t[4]=(l*F-o*k-c*b)*N,t[5]=(e*k-s*F+r*b)*N,t[6]=(p*y-g*C-m*M)*N,t[7]=(h*C-u*y+d*M)*N,t[8]=(o*D-a*F+c*v)*N,t[9]=(n*F-e*D-r*v)*N,t[10]=(g*A-x*y+m*_)*N,t[11]=(f*y-h*A-d*_)*N,t[12]=(a*b-o*P-l*v)*N,t[13]=(e*P-n*b+s*v)*N,t[14]=(x*M-g*T-p*_)*N,t[15]=(h*T-f*M+u*_)*N,this}scale(t){const e=this.elements,n=t.x,s=t.y,r=t.z;return e[0]*=n,e[4]*=s,e[8]*=r,e[1]*=n,e[5]*=s,e[9]*=r,e[2]*=n,e[6]*=s,e[10]*=r,e[3]*=n,e[7]*=s,e[11]*=r,this}getMaxScaleOnAxis(){const t=this.elements,e=t[0]*t[0]+t[1]*t[1]+t[2]*t[2],n=t[4]*t[4]+t[5]*t[5]+t[6]*t[6],s=t[8]*t[8]+t[9]*t[9]+t[10]*t[10];return Math.sqrt(Math.max(e,n,s))}makeTranslation(t,e,n){return t.isVector3?this.set(1,0,0,t.x,0,1,0,t.y,0,0,1,t.z,0,0,0,1):this.set(1,0,0,t,0,1,0,e,0,0,1,n,0,0,0,1),this}makeRotationX(t){const e=Math.cos(t),n=Math.sin(t);return this.set(1,0,0,0,0,e,-n,0,0,n,e,0,0,0,0,1),this}makeRotationY(t){const e=Math.cos(t),n=Math.sin(t);return this.set(e,0,n,0,0,1,0,0,-n,0,e,0,0,0,0,1),this}makeRotationZ(t){const e=Math.cos(t),n=Math.sin(t);return this.set(e,-n,0,0,n,e,0,0,0,0,1,0,0,0,0,1),this}makeRotationAxis(t,e){const n=Math.cos(e),s=Math.sin(e),r=1-n,o=t.x,a=t.y,l=t.z,c=r*o,h=r*a;return this.set(c*o+n,c*a-s*l,c*l+s*a,0,c*a+s*l,h*a+n,h*l-s*o,0,c*l-s*a,h*l+s*o,r*l*l+n,0,0,0,0,1),this}makeScale(t,e,n){return this.set(t,0,0,0,0,e,0,0,0,0,n,0,0,0,0,1),this}makeShear(t,e,n,s,r,o){return this.set(1,n,r,0,t,1,o,0,e,s,1,0,0,0,0,1),this}compose(t,e,n){const s=this.elements,r=e._x,o=e._y,a=e._z,l=e._w,c=r+r,h=o+o,f=a+a,u=r*c,d=r*h,g=r*f,x=o*h,p=o*f,m=a*f,_=l*c,M=l*h,y=l*f,T=n.x,A=n.y,C=n.z;return s[0]=(1-(x+m))*T,s[1]=(d+y)*T,s[2]=(g-M)*T,s[3]=0,s[4]=(d-y)*A,s[5]=(1-(u+m))*A,s[6]=(p+_)*A,s[7]=0,s[8]=(g+M)*C,s[9]=(p-_)*C,s[10]=(1-(u+x))*C,s[11]=0,s[12]=t.x,s[13]=t.y,s[14]=t.z,s[15]=1,this}decompose(t,e,n){const s=this.elements;t.x=s[12],t.y=s[13],t.z=s[14];const r=this.determinant();if(r===0)return n.set(1,1,1),e.identity(),this;let o=us.set(s[0],s[1],s[2]).length();const a=us.set(s[4],s[5],s[6]).length(),l=us.set(s[8],s[9],s[10]).length();r<0&&(o=-o),kn.copy(this);const c=1/o,h=1/a,f=1/l;return kn.elements[0]*=c,kn.elements[1]*=c,kn.elements[2]*=c,kn.elements[4]*=h,kn.elements[5]*=h,kn.elements[6]*=h,kn.elements[8]*=f,kn.elements[9]*=f,kn.elements[10]*=f,e.setFromRotationMatrix(kn),n.x=o,n.y=a,n.z=l,this}makePerspective(t,e,n,s,r,o,a=$n,l=!1){const c=this.elements,h=2*r/(e-t),f=2*r/(n-s),u=(e+t)/(e-t),d=(n+s)/(n-s);let g,x;if(l)g=r/(o-r),x=o*r/(o-r);else if(a===$n)g=-(o+r)/(o-r),x=-2*o*r/(o-r);else if(a===wr)g=-o/(o-r),x=-o*r/(o-r);else throw new Error("THREE.Matrix4.makePerspective(): Invalid coordinate system: "+a);return c[0]=h,c[4]=0,c[8]=u,c[12]=0,c[1]=0,c[5]=f,c[9]=d,c[13]=0,c[2]=0,c[6]=0,c[10]=g,c[14]=x,c[3]=0,c[7]=0,c[11]=-1,c[15]=0,this}makeOrthographic(t,e,n,s,r,o,a=$n,l=!1){const c=this.elements,h=2/(e-t),f=2/(n-s),u=-(e+t)/(e-t),d=-(n+s)/(n-s);let g,x;if(l)g=1/(o-r),x=o/(o-r);else if(a===$n)g=-2/(o-r),x=-(o+r)/(o-r);else if(a===wr)g=-1/(o-r),x=-r/(o-r);else throw new Error("THREE.Matrix4.makeOrthographic(): Invalid coordinate system: "+a);return c[0]=h,c[4]=0,c[8]=0,c[12]=u,c[1]=0,c[5]=f,c[9]=0,c[13]=d,c[2]=0,c[6]=0,c[10]=g,c[14]=x,c[3]=0,c[7]=0,c[11]=0,c[15]=1,this}equals(t){const e=this.elements,n=t.elements;for(let s=0;s<16;s++)if(e[s]!==n[s])return!1;return!0}fromArray(t,e=0){for(let n=0;n<16;n++)this.elements[n]=t[n+e];return this}toArray(t=[],e=0){const n=this.elements;return t[e]=n[0],t[e+1]=n[1],t[e+2]=n[2],t[e+3]=n[3],t[e+4]=n[4],t[e+5]=n[5],t[e+6]=n[6],t[e+7]=n[7],t[e+8]=n[8],t[e+9]=n[9],t[e+10]=n[10],t[e+11]=n[11],t[e+12]=n[12],t[e+13]=n[13],t[e+14]=n[14],t[e+15]=n[15],t}}const us=new O,kn=new Ee,of=new O(0,0,0),af=new O(1,1,1),bi=new O,Nr=new O,An=new O,El=new Ee,Tl=new zn;class ni{constructor(t=0,e=0,n=0,s=ni.DEFAULT_ORDER){this.isEuler=!0,this._x=t,this._y=e,this._z=n,this._order=s}get x(){return this._x}set x(t){this._x=t,this._onChangeCallback()}get y(){return this._y}set y(t){this._y=t,this._onChangeCallback()}get z(){return this._z}set z(t){this._z=t,this._onChangeCallback()}get order(){return this._order}set order(t){this._order=t,this._onChangeCallback()}set(t,e,n,s=this._order){return this._x=t,this._y=e,this._z=n,this._order=s,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._order)}copy(t){return this._x=t._x,this._y=t._y,this._z=t._z,this._order=t._order,this._onChangeCallback(),this}setFromRotationMatrix(t,e=this._order,n=!0){const s=t.elements,r=s[0],o=s[4],a=s[8],l=s[1],c=s[5],h=s[9],f=s[2],u=s[6],d=s[10];switch(e){case"XYZ":this._y=Math.asin(me(a,-1,1)),Math.abs(a)<.9999999?(this._x=Math.atan2(-h,d),this._z=Math.atan2(-o,r)):(this._x=Math.atan2(u,c),this._z=0);break;case"YXZ":this._x=Math.asin(-me(h,-1,1)),Math.abs(h)<.9999999?(this._y=Math.atan2(a,d),this._z=Math.atan2(l,c)):(this._y=Math.atan2(-f,r),this._z=0);break;case"ZXY":this._x=Math.asin(me(u,-1,1)),Math.abs(u)<.9999999?(this._y=Math.atan2(-f,d),this._z=Math.atan2(-o,c)):(this._y=0,this._z=Math.atan2(l,r));break;case"ZYX":this._y=Math.asin(-me(f,-1,1)),Math.abs(f)<.9999999?(this._x=Math.atan2(u,d),this._z=Math.atan2(l,r)):(this._x=0,this._z=Math.atan2(-o,c));break;case"YZX":this._z=Math.asin(me(l,-1,1)),Math.abs(l)<.9999999?(this._x=Math.atan2(-h,c),this._y=Math.atan2(-f,r)):(this._x=0,this._y=Math.atan2(a,d));break;case"XZY":this._z=Math.asin(-me(o,-1,1)),Math.abs(o)<.9999999?(this._x=Math.atan2(u,c),this._y=Math.atan2(a,r)):(this._x=Math.atan2(-h,d),this._y=0);break;default:le("Euler: .setFromRotationMatrix() encountered an unknown order: "+e)}return this._order=e,n===!0&&this._onChangeCallback(),this}setFromQuaternion(t,e,n){return El.makeRotationFromQuaternion(t),this.setFromRotationMatrix(El,e,n)}setFromVector3(t,e=this._order){return this.set(t.x,t.y,t.z,e)}reorder(t){return Tl.setFromEuler(this),this.setFromQuaternion(Tl,t)}equals(t){return t._x===this._x&&t._y===this._y&&t._z===this._z&&t._order===this._order}fromArray(t){return this._x=t[0],this._y=t[1],this._z=t[2],t[3]!==void 0&&(this._order=t[3]),this._onChangeCallback(),this}toArray(t=[],e=0){return t[e]=this._x,t[e+1]=this._y,t[e+2]=this._z,t[e+3]=this._order,t}_onChange(t){return this._onChangeCallback=t,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._order}}ni.DEFAULT_ORDER="XYZ";class fh{constructor(){this.mask=1}set(t){this.mask=(1<<t|0)>>>0}enable(t){this.mask|=1<<t|0}enableAll(){this.mask=-1}toggle(t){this.mask^=1<<t|0}disable(t){this.mask&=~(1<<t|0)}disableAll(){this.mask=0}test(t){return(this.mask&t.mask)!==0}isEnabled(t){return(this.mask&(1<<t|0))!==0}}let lf=0;const Al=new O,fs=new zn,ai=new Ee,Fr=new O,Zs=new O,cf=new O,hf=new zn,Cl=new O(1,0,0),Rl=new O(0,1,0),Pl=new O(0,0,1),Dl={type:"added"},uf={type:"removed"},ds={type:"childadded",child:null},ea={type:"childremoved",child:null};class Ne extends es{constructor(){super(),this.isObject3D=!0,Object.defineProperty(this,"id",{value:lf++}),this.uuid=ns(),this.name="",this.type="Object3D",this.parent=null,this.children=[],this.up=Ne.DEFAULT_UP.clone();const t=new O,e=new ni,n=new zn,s=new O(1,1,1);function r(){n.setFromEuler(e,!1)}function o(){e.setFromQuaternion(n,void 0,!1)}e._onChange(r),n._onChange(o),Object.defineProperties(this,{position:{configurable:!0,enumerable:!0,value:t},rotation:{configurable:!0,enumerable:!0,value:e},quaternion:{configurable:!0,enumerable:!0,value:n},scale:{configurable:!0,enumerable:!0,value:s},modelViewMatrix:{value:new Ee},normalMatrix:{value:new de}}),this.matrix=new Ee,this.matrixWorld=new Ee,this.matrixAutoUpdate=Ne.DEFAULT_MATRIX_AUTO_UPDATE,this.matrixWorldAutoUpdate=Ne.DEFAULT_MATRIX_WORLD_AUTO_UPDATE,this.matrixWorldNeedsUpdate=!1,this.layers=new fh,this.visible=!0,this.castShadow=!1,this.receiveShadow=!1,this.frustumCulled=!0,this.renderOrder=0,this.animations=[],this.customDepthMaterial=void 0,this.customDistanceMaterial=void 0,this.static=!1,this.userData={},this.pivot=null}onBeforeShadow(){}onAfterShadow(){}onBeforeRender(){}onAfterRender(){}applyMatrix4(t){this.matrixAutoUpdate&&this.updateMatrix(),this.matrix.premultiply(t),this.matrix.decompose(this.position,this.quaternion,this.scale)}applyQuaternion(t){return this.quaternion.premultiply(t),this}setRotationFromAxisAngle(t,e){this.quaternion.setFromAxisAngle(t,e)}setRotationFromEuler(t){this.quaternion.setFromEuler(t,!0)}setRotationFromMatrix(t){this.quaternion.setFromRotationMatrix(t)}setRotationFromQuaternion(t){this.quaternion.copy(t)}rotateOnAxis(t,e){return fs.setFromAxisAngle(t,e),this.quaternion.multiply(fs),this}rotateOnWorldAxis(t,e){return fs.setFromAxisAngle(t,e),this.quaternion.premultiply(fs),this}rotateX(t){return this.rotateOnAxis(Cl,t)}rotateY(t){return this.rotateOnAxis(Rl,t)}rotateZ(t){return this.rotateOnAxis(Pl,t)}translateOnAxis(t,e){return Al.copy(t).applyQuaternion(this.quaternion),this.position.add(Al.multiplyScalar(e)),this}translateX(t){return this.translateOnAxis(Cl,t)}translateY(t){return this.translateOnAxis(Rl,t)}translateZ(t){return this.translateOnAxis(Pl,t)}localToWorld(t){return this.updateWorldMatrix(!0,!1),t.applyMatrix4(this.matrixWorld)}worldToLocal(t){return this.updateWorldMatrix(!0,!1),t.applyMatrix4(ai.copy(this.matrixWorld).invert())}lookAt(t,e,n){t.isVector3?Fr.copy(t):Fr.set(t,e,n);const s=this.parent;this.updateWorldMatrix(!0,!1),Zs.setFromMatrixPosition(this.matrixWorld),this.isCamera||this.isLight?ai.lookAt(Zs,Fr,this.up):ai.lookAt(Fr,Zs,this.up),this.quaternion.setFromRotationMatrix(ai),s&&(ai.extractRotation(s.matrixWorld),fs.setFromRotationMatrix(ai),this.quaternion.premultiply(fs.invert()))}add(t){if(arguments.length>1){for(let e=0;e<arguments.length;e++)this.add(arguments[e]);return this}return t===this?(Me("Object3D.add: object can't be added as a child of itself.",t),this):(t&&t.isObject3D?(t.removeFromParent(),t.parent=this,this.children.push(t),t.dispatchEvent(Dl),ds.child=t,this.dispatchEvent(ds),ds.child=null):Me("Object3D.add: object not an instance of THREE.Object3D.",t),this)}remove(t){if(arguments.length>1){for(let n=0;n<arguments.length;n++)this.remove(arguments[n]);return this}const e=this.children.indexOf(t);return e!==-1&&(t.parent=null,this.children.splice(e,1),t.dispatchEvent(uf),ea.child=t,this.dispatchEvent(ea),ea.child=null),this}removeFromParent(){const t=this.parent;return t!==null&&t.remove(this),this}clear(){return this.remove(...this.children)}attach(t){return this.updateWorldMatrix(!0,!1),ai.copy(this.matrixWorld).invert(),t.parent!==null&&(t.parent.updateWorldMatrix(!0,!1),ai.multiply(t.parent.matrixWorld)),t.applyMatrix4(ai),t.removeFromParent(),t.parent=this,this.children.push(t),t.updateWorldMatrix(!1,!0),t.dispatchEvent(Dl),ds.child=t,this.dispatchEvent(ds),ds.child=null,this}getObjectById(t){return this.getObjectByProperty("id",t)}getObjectByName(t){return this.getObjectByProperty("name",t)}getObjectByProperty(t,e){if(this[t]===e)return this;for(let n=0,s=this.children.length;n<s;n++){const o=this.children[n].getObjectByProperty(t,e);if(o!==void 0)return o}}getObjectsByProperty(t,e,n=[]){this[t]===e&&n.push(this);const s=this.children;for(let r=0,o=s.length;r<o;r++)s[r].getObjectsByProperty(t,e,n);return n}getWorldPosition(t){return this.updateWorldMatrix(!0,!1),t.setFromMatrixPosition(this.matrixWorld)}getWorldQuaternion(t){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(Zs,t,cf),t}getWorldScale(t){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(Zs,hf,t),t}getWorldDirection(t){this.updateWorldMatrix(!0,!1);const e=this.matrixWorld.elements;return t.set(e[8],e[9],e[10]).normalize()}raycast(){}traverse(t){t(this);const e=this.children;for(let n=0,s=e.length;n<s;n++)e[n].traverse(t)}traverseVisible(t){if(this.visible===!1)return;t(this);const e=this.children;for(let n=0,s=e.length;n<s;n++)e[n].traverseVisible(t)}traverseAncestors(t){const e=this.parent;e!==null&&(t(e),e.traverseAncestors(t))}updateMatrix(){this.matrix.compose(this.position,this.quaternion,this.scale);const t=this.pivot;if(t!==null){const e=t.x,n=t.y,s=t.z,r=this.matrix.elements;r[12]+=e-r[0]*e-r[4]*n-r[8]*s,r[13]+=n-r[1]*e-r[5]*n-r[9]*s,r[14]+=s-r[2]*e-r[6]*n-r[10]*s}this.matrixWorldNeedsUpdate=!0}updateMatrixWorld(t){this.matrixAutoUpdate&&this.updateMatrix(),(this.matrixWorldNeedsUpdate||t)&&(this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),this.matrixWorldNeedsUpdate=!1,t=!0);const e=this.children;for(let n=0,s=e.length;n<s;n++)e[n].updateMatrixWorld(t)}updateWorldMatrix(t,e){const n=this.parent;if(t===!0&&n!==null&&n.updateWorldMatrix(!0,!1),this.matrixAutoUpdate&&this.updateMatrix(),this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),e===!0){const s=this.children;for(let r=0,o=s.length;r<o;r++)s[r].updateWorldMatrix(!1,!0)}}toJSON(t){const e=t===void 0||typeof t=="string",n={};e&&(t={geometries:{},materials:{},textures:{},images:{},shapes:{},skeletons:{},animations:{},nodes:{}},n.metadata={version:4.7,type:"Object",generator:"Object3D.toJSON"});const s={};s.uuid=this.uuid,s.type=this.type,this.name!==""&&(s.name=this.name),this.castShadow===!0&&(s.castShadow=!0),this.receiveShadow===!0&&(s.receiveShadow=!0),this.visible===!1&&(s.visible=!1),this.frustumCulled===!1&&(s.frustumCulled=!1),this.renderOrder!==0&&(s.renderOrder=this.renderOrder),this.static!==!1&&(s.static=this.static),Object.keys(this.userData).length>0&&(s.userData=this.userData),s.layers=this.layers.mask,s.matrix=this.matrix.toArray(),s.up=this.up.toArray(),this.pivot!==null&&(s.pivot=this.pivot.toArray()),this.matrixAutoUpdate===!1&&(s.matrixAutoUpdate=!1),this.morphTargetDictionary!==void 0&&(s.morphTargetDictionary=Object.assign({},this.morphTargetDictionary)),this.morphTargetInfluences!==void 0&&(s.morphTargetInfluences=this.morphTargetInfluences.slice()),this.isInstancedMesh&&(s.type="InstancedMesh",s.count=this.count,s.instanceMatrix=this.instanceMatrix.toJSON(),this.instanceColor!==null&&(s.instanceColor=this.instanceColor.toJSON())),this.isBatchedMesh&&(s.type="BatchedMesh",s.perObjectFrustumCulled=this.perObjectFrustumCulled,s.sortObjects=this.sortObjects,s.drawRanges=this._drawRanges,s.reservedRanges=this._reservedRanges,s.geometryInfo=this._geometryInfo.map(a=>({...a,boundingBox:a.boundingBox?a.boundingBox.toJSON():void 0,boundingSphere:a.boundingSphere?a.boundingSphere.toJSON():void 0})),s.instanceInfo=this._instanceInfo.map(a=>({...a})),s.availableInstanceIds=this._availableInstanceIds.slice(),s.availableGeometryIds=this._availableGeometryIds.slice(),s.nextIndexStart=this._nextIndexStart,s.nextVertexStart=this._nextVertexStart,s.geometryCount=this._geometryCount,s.maxInstanceCount=this._maxInstanceCount,s.maxVertexCount=this._maxVertexCount,s.maxIndexCount=this._maxIndexCount,s.geometryInitialized=this._geometryInitialized,s.matricesTexture=this._matricesTexture.toJSON(t),s.indirectTexture=this._indirectTexture.toJSON(t),this._colorsTexture!==null&&(s.colorsTexture=this._colorsTexture.toJSON(t)),this.boundingSphere!==null&&(s.boundingSphere=this.boundingSphere.toJSON()),this.boundingBox!==null&&(s.boundingBox=this.boundingBox.toJSON()));function r(a,l){return a[l.uuid]===void 0&&(a[l.uuid]=l.toJSON(t)),l.uuid}if(this.isScene)this.background&&(this.background.isColor?s.background=this.background.toJSON():this.background.isTexture&&(s.background=this.background.toJSON(t).uuid)),this.environment&&this.environment.isTexture&&this.environment.isRenderTargetTexture!==!0&&(s.environment=this.environment.toJSON(t).uuid);else if(this.isMesh||this.isLine||this.isPoints){s.geometry=r(t.geometries,this.geometry);const a=this.geometry.parameters;if(a!==void 0&&a.shapes!==void 0){const l=a.shapes;if(Array.isArray(l))for(let c=0,h=l.length;c<h;c++){const f=l[c];r(t.shapes,f)}else r(t.shapes,l)}}if(this.isSkinnedMesh&&(s.bindMode=this.bindMode,s.bindMatrix=this.bindMatrix.toArray(),this.skeleton!==void 0&&(r(t.skeletons,this.skeleton),s.skeleton=this.skeleton.uuid)),this.material!==void 0)if(Array.isArray(this.material)){const a=[];for(let l=0,c=this.material.length;l<c;l++)a.push(r(t.materials,this.material[l]));s.material=a}else s.material=r(t.materials,this.material);if(this.children.length>0){s.children=[];for(let a=0;a<this.children.length;a++)s.children.push(this.children[a].toJSON(t).object)}if(this.animations.length>0){s.animations=[];for(let a=0;a<this.animations.length;a++){const l=this.animations[a];s.animations.push(r(t.animations,l))}}if(e){const a=o(t.geometries),l=o(t.materials),c=o(t.textures),h=o(t.images),f=o(t.shapes),u=o(t.skeletons),d=o(t.animations),g=o(t.nodes);a.length>0&&(n.geometries=a),l.length>0&&(n.materials=l),c.length>0&&(n.textures=c),h.length>0&&(n.images=h),f.length>0&&(n.shapes=f),u.length>0&&(n.skeletons=u),d.length>0&&(n.animations=d),g.length>0&&(n.nodes=g)}return n.object=s,n;function o(a){const l=[];for(const c in a){const h=a[c];delete h.metadata,l.push(h)}return l}}clone(t){return new this.constructor().copy(this,t)}copy(t,e=!0){if(this.name=t.name,this.up.copy(t.up),this.position.copy(t.position),this.rotation.order=t.rotation.order,this.quaternion.copy(t.quaternion),this.scale.copy(t.scale),t.pivot!==null&&(this.pivot=t.pivot.clone()),this.matrix.copy(t.matrix),this.matrixWorld.copy(t.matrixWorld),this.matrixAutoUpdate=t.matrixAutoUpdate,this.matrixWorldAutoUpdate=t.matrixWorldAutoUpdate,this.matrixWorldNeedsUpdate=t.matrixWorldNeedsUpdate,this.layers.mask=t.layers.mask,this.visible=t.visible,this.castShadow=t.castShadow,this.receiveShadow=t.receiveShadow,this.frustumCulled=t.frustumCulled,this.renderOrder=t.renderOrder,this.static=t.static,this.animations=t.animations.slice(),this.userData=JSON.parse(JSON.stringify(t.userData)),e===!0)for(let n=0;n<t.children.length;n++){const s=t.children[n];this.add(s.clone())}return this}}Ne.DEFAULT_UP=new O(0,1,0);Ne.DEFAULT_MATRIX_AUTO_UPDATE=!0;Ne.DEFAULT_MATRIX_WORLD_AUTO_UPDATE=!0;class We extends Ne{constructor(){super(),this.isGroup=!0,this.type="Group"}}const ff={type:"move"};class na{constructor(){this._targetRay=null,this._grip=null,this._hand=null}getHandSpace(){return this._hand===null&&(this._hand=new We,this._hand.matrixAutoUpdate=!1,this._hand.visible=!1,this._hand.joints={},this._hand.inputState={pinching:!1}),this._hand}getTargetRaySpace(){return this._targetRay===null&&(this._targetRay=new We,this._targetRay.matrixAutoUpdate=!1,this._targetRay.visible=!1,this._targetRay.hasLinearVelocity=!1,this._targetRay.linearVelocity=new O,this._targetRay.hasAngularVelocity=!1,this._targetRay.angularVelocity=new O),this._targetRay}getGripSpace(){return this._grip===null&&(this._grip=new We,this._grip.matrixAutoUpdate=!1,this._grip.visible=!1,this._grip.hasLinearVelocity=!1,this._grip.linearVelocity=new O,this._grip.hasAngularVelocity=!1,this._grip.angularVelocity=new O),this._grip}dispatchEvent(t){return this._targetRay!==null&&this._targetRay.dispatchEvent(t),this._grip!==null&&this._grip.dispatchEvent(t),this._hand!==null&&this._hand.dispatchEvent(t),this}connect(t){if(t&&t.hand){const e=this._hand;if(e)for(const n of t.hand.values())this._getHandJoint(e,n)}return this.dispatchEvent({type:"connected",data:t}),this}disconnect(t){return this.dispatchEvent({type:"disconnected",data:t}),this._targetRay!==null&&(this._targetRay.visible=!1),this._grip!==null&&(this._grip.visible=!1),this._hand!==null&&(this._hand.visible=!1),this}update(t,e,n){let s=null,r=null,o=null;const a=this._targetRay,l=this._grip,c=this._hand;if(t&&e.session.visibilityState!=="visible-blurred"){if(c&&t.hand){o=!0;for(const x of t.hand.values()){const p=e.getJointPose(x,n),m=this._getHandJoint(c,x);p!==null&&(m.matrix.fromArray(p.transform.matrix),m.matrix.decompose(m.position,m.rotation,m.scale),m.matrixWorldNeedsUpdate=!0,m.jointRadius=p.radius),m.visible=p!==null}const h=c.joints["index-finger-tip"],f=c.joints["thumb-tip"],u=h.position.distanceTo(f.position),d=.02,g=.005;c.inputState.pinching&&u>d+g?(c.inputState.pinching=!1,this.dispatchEvent({type:"pinchend",handedness:t.handedness,target:this})):!c.inputState.pinching&&u<=d-g&&(c.inputState.pinching=!0,this.dispatchEvent({type:"pinchstart",handedness:t.handedness,target:this}))}else l!==null&&t.gripSpace&&(r=e.getPose(t.gripSpace,n),r!==null&&(l.matrix.fromArray(r.transform.matrix),l.matrix.decompose(l.position,l.rotation,l.scale),l.matrixWorldNeedsUpdate=!0,r.linearVelocity?(l.hasLinearVelocity=!0,l.linearVelocity.copy(r.linearVelocity)):l.hasLinearVelocity=!1,r.angularVelocity?(l.hasAngularVelocity=!0,l.angularVelocity.copy(r.angularVelocity)):l.hasAngularVelocity=!1));a!==null&&(s=e.getPose(t.targetRaySpace,n),s===null&&r!==null&&(s=r),s!==null&&(a.matrix.fromArray(s.transform.matrix),a.matrix.decompose(a.position,a.rotation,a.scale),a.matrixWorldNeedsUpdate=!0,s.linearVelocity?(a.hasLinearVelocity=!0,a.linearVelocity.copy(s.linearVelocity)):a.hasLinearVelocity=!1,s.angularVelocity?(a.hasAngularVelocity=!0,a.angularVelocity.copy(s.angularVelocity)):a.hasAngularVelocity=!1,this.dispatchEvent(ff)))}return a!==null&&(a.visible=s!==null),l!==null&&(l.visible=r!==null),c!==null&&(c.visible=o!==null),this}_getHandJoint(t,e){if(t.joints[e.jointName]===void 0){const n=new We;n.matrixAutoUpdate=!1,n.visible=!1,t.joints[e.jointName]=n,t.add(n)}return t.joints[e.jointName]}}const dh={aliceblue:15792383,antiquewhite:16444375,aqua:65535,aquamarine:8388564,azure:15794175,beige:16119260,bisque:16770244,black:0,blanchedalmond:16772045,blue:255,blueviolet:9055202,brown:10824234,burlywood:14596231,cadetblue:6266528,chartreuse:8388352,chocolate:13789470,coral:16744272,cornflowerblue:6591981,cornsilk:16775388,crimson:14423100,cyan:65535,darkblue:139,darkcyan:35723,darkgoldenrod:12092939,darkgray:11119017,darkgreen:25600,darkgrey:11119017,darkkhaki:12433259,darkmagenta:9109643,darkolivegreen:5597999,darkorange:16747520,darkorchid:10040012,darkred:9109504,darksalmon:15308410,darkseagreen:9419919,darkslateblue:4734347,darkslategray:3100495,darkslategrey:3100495,darkturquoise:52945,darkviolet:9699539,deeppink:16716947,deepskyblue:49151,dimgray:6908265,dimgrey:6908265,dodgerblue:2003199,firebrick:11674146,floralwhite:16775920,forestgreen:2263842,fuchsia:16711935,gainsboro:14474460,ghostwhite:16316671,gold:16766720,goldenrod:14329120,gray:8421504,green:32768,greenyellow:11403055,grey:8421504,honeydew:15794160,hotpink:16738740,indianred:13458524,indigo:4915330,ivory:16777200,khaki:15787660,lavender:15132410,lavenderblush:16773365,lawngreen:8190976,lemonchiffon:16775885,lightblue:11393254,lightcoral:15761536,lightcyan:14745599,lightgoldenrodyellow:16448210,lightgray:13882323,lightgreen:9498256,lightgrey:13882323,lightpink:16758465,lightsalmon:16752762,lightseagreen:2142890,lightskyblue:8900346,lightslategray:7833753,lightslategrey:7833753,lightsteelblue:11584734,lightyellow:16777184,lime:65280,limegreen:3329330,linen:16445670,magenta:16711935,maroon:8388608,mediumaquamarine:6737322,mediumblue:205,mediumorchid:12211667,mediumpurple:9662683,mediumseagreen:3978097,mediumslateblue:8087790,mediumspringgreen:64154,mediumturquoise:4772300,mediumvioletred:13047173,midnightblue:1644912,mintcream:16121850,mistyrose:16770273,moccasin:16770229,navajowhite:16768685,navy:128,oldlace:16643558,olive:8421376,olivedrab:7048739,orange:16753920,orangered:16729344,orchid:14315734,palegoldenrod:15657130,palegreen:10025880,paleturquoise:11529966,palevioletred:14381203,papayawhip:16773077,peachpuff:16767673,peru:13468991,pink:16761035,plum:14524637,powderblue:11591910,purple:8388736,rebeccapurple:6697881,red:16711680,rosybrown:12357519,royalblue:4286945,saddlebrown:9127187,salmon:16416882,sandybrown:16032864,seagreen:3050327,seashell:16774638,sienna:10506797,silver:12632256,skyblue:8900331,slateblue:6970061,slategray:7372944,slategrey:7372944,snow:16775930,springgreen:65407,steelblue:4620980,tan:13808780,teal:32896,thistle:14204888,tomato:16737095,turquoise:4251856,violet:15631086,wheat:16113331,white:16777215,whitesmoke:16119285,yellow:16776960,yellowgreen:10145074},wi={h:0,s:0,l:0},Or={h:0,s:0,l:0};function ia(i,t,e){return e<0&&(e+=1),e>1&&(e-=1),e<1/6?i+(t-i)*6*e:e<1/2?t:e<2/3?i+(t-i)*6*(2/3-e):i}class oe{constructor(t,e,n){return this.isColor=!0,this.r=1,this.g=1,this.b=1,this.set(t,e,n)}set(t,e,n){if(e===void 0&&n===void 0){const s=t;s&&s.isColor?this.copy(s):typeof s=="number"?this.setHex(s):typeof s=="string"&&this.setStyle(s)}else this.setRGB(t,e,n);return this}setScalar(t){return this.r=t,this.g=t,this.b=t,this}setHex(t,e=hn){return t=Math.floor(t),this.r=(t>>16&255)/255,this.g=(t>>8&255)/255,this.b=(t&255)/255,ye.colorSpaceToWorking(this,e),this}setRGB(t,e,n,s=ye.workingColorSpace){return this.r=t,this.g=e,this.b=n,ye.colorSpaceToWorking(this,s),this}setHSL(t,e,n,s=ye.workingColorSpace){if(t=Z0(t,1),e=me(e,0,1),n=me(n,0,1),e===0)this.r=this.g=this.b=n;else{const r=n<=.5?n*(1+e):n+e-n*e,o=2*n-r;this.r=ia(o,r,t+1/3),this.g=ia(o,r,t),this.b=ia(o,r,t-1/3)}return ye.colorSpaceToWorking(this,s),this}setStyle(t,e=hn){function n(r){r!==void 0&&parseFloat(r)<1&&le("Color: Alpha component of "+t+" will be ignored.")}let s;if(s=/^(\w+)\(([^\)]*)\)/.exec(t)){let r;const o=s[1],a=s[2];switch(o){case"rgb":case"rgba":if(r=/^\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(a))return n(r[4]),this.setRGB(Math.min(255,parseInt(r[1],10))/255,Math.min(255,parseInt(r[2],10))/255,Math.min(255,parseInt(r[3],10))/255,e);if(r=/^\s*(\d+)\%\s*,\s*(\d+)\%\s*,\s*(\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(a))return n(r[4]),this.setRGB(Math.min(100,parseInt(r[1],10))/100,Math.min(100,parseInt(r[2],10))/100,Math.min(100,parseInt(r[3],10))/100,e);break;case"hsl":case"hsla":if(r=/^\s*(\d*\.?\d+)\s*,\s*(\d*\.?\d+)\%\s*,\s*(\d*\.?\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(a))return n(r[4]),this.setHSL(parseFloat(r[1])/360,parseFloat(r[2])/100,parseFloat(r[3])/100,e);break;default:le("Color: Unknown color model "+t)}}else if(s=/^\#([A-Fa-f\d]+)$/.exec(t)){const r=s[1],o=r.length;if(o===3)return this.setRGB(parseInt(r.charAt(0),16)/15,parseInt(r.charAt(1),16)/15,parseInt(r.charAt(2),16)/15,e);if(o===6)return this.setHex(parseInt(r,16),e);le("Color: Invalid hex color "+t)}else if(t&&t.length>0)return this.setColorName(t,e);return this}setColorName(t,e=hn){const n=dh[t.toLowerCase()];return n!==void 0?this.setHex(n,e):le("Color: Unknown color "+t),this}clone(){return new this.constructor(this.r,this.g,this.b)}copy(t){return this.r=t.r,this.g=t.g,this.b=t.b,this}copySRGBToLinear(t){return this.r=_i(t.r),this.g=_i(t.g),this.b=_i(t.b),this}copyLinearToSRGB(t){return this.r=Ds(t.r),this.g=Ds(t.g),this.b=Ds(t.b),this}convertSRGBToLinear(){return this.copySRGBToLinear(this),this}convertLinearToSRGB(){return this.copyLinearToSRGB(this),this}getHex(t=hn){return ye.workingToColorSpace(cn.copy(this),t),Math.round(me(cn.r*255,0,255))*65536+Math.round(me(cn.g*255,0,255))*256+Math.round(me(cn.b*255,0,255))}getHexString(t=hn){return("000000"+this.getHex(t).toString(16)).slice(-6)}getHSL(t,e=ye.workingColorSpace){ye.workingToColorSpace(cn.copy(this),e);const n=cn.r,s=cn.g,r=cn.b,o=Math.max(n,s,r),a=Math.min(n,s,r);let l,c;const h=(a+o)/2;if(a===o)l=0,c=0;else{const f=o-a;switch(c=h<=.5?f/(o+a):f/(2-o-a),o){case n:l=(s-r)/f+(s<r?6:0);break;case s:l=(r-n)/f+2;break;case r:l=(n-s)/f+4;break}l/=6}return t.h=l,t.s=c,t.l=h,t}getRGB(t,e=ye.workingColorSpace){return ye.workingToColorSpace(cn.copy(this),e),t.r=cn.r,t.g=cn.g,t.b=cn.b,t}getStyle(t=hn){ye.workingToColorSpace(cn.copy(this),t);const e=cn.r,n=cn.g,s=cn.b;return t!==hn?`color(${t} ${e.toFixed(3)} ${n.toFixed(3)} ${s.toFixed(3)})`:`rgb(${Math.round(e*255)},${Math.round(n*255)},${Math.round(s*255)})`}offsetHSL(t,e,n){return this.getHSL(wi),this.setHSL(wi.h+t,wi.s+e,wi.l+n)}add(t){return this.r+=t.r,this.g+=t.g,this.b+=t.b,this}addColors(t,e){return this.r=t.r+e.r,this.g=t.g+e.g,this.b=t.b+e.b,this}addScalar(t){return this.r+=t,this.g+=t,this.b+=t,this}sub(t){return this.r=Math.max(0,this.r-t.r),this.g=Math.max(0,this.g-t.g),this.b=Math.max(0,this.b-t.b),this}multiply(t){return this.r*=t.r,this.g*=t.g,this.b*=t.b,this}multiplyScalar(t){return this.r*=t,this.g*=t,this.b*=t,this}lerp(t,e){return this.r+=(t.r-this.r)*e,this.g+=(t.g-this.g)*e,this.b+=(t.b-this.b)*e,this}lerpColors(t,e,n){return this.r=t.r+(e.r-t.r)*n,this.g=t.g+(e.g-t.g)*n,this.b=t.b+(e.b-t.b)*n,this}lerpHSL(t,e){this.getHSL(wi),t.getHSL(Or);const n=gr(wi.h,Or.h,e),s=gr(wi.s,Or.s,e),r=gr(wi.l,Or.l,e);return this.setHSL(n,s,r),this}setFromVector3(t){return this.r=t.x,this.g=t.y,this.b=t.z,this}applyMatrix3(t){const e=this.r,n=this.g,s=this.b,r=t.elements;return this.r=r[0]*e+r[3]*n+r[6]*s,this.g=r[1]*e+r[4]*n+r[7]*s,this.b=r[2]*e+r[5]*n+r[8]*s,this}equals(t){return t.r===this.r&&t.g===this.g&&t.b===this.b}fromArray(t,e=0){return this.r=t[e],this.g=t[e+1],this.b=t[e+2],this}toArray(t=[],e=0){return t[e]=this.r,t[e+1]=this.g,t[e+2]=this.b,t}fromBufferAttribute(t,e){return this.r=t.getX(e),this.g=t.getY(e),this.b=t.getZ(e),this}toJSON(){return this.getHex()}*[Symbol.iterator](){yield this.r,yield this.g,yield this.b}}const cn=new oe;oe.NAMES=dh;class J0{constructor(t,e=25e-5){this.isFogExp2=!0,this.name="",this.color=new oe(t),this.density=e}clone(){return new J0(this.color,this.density)}toJSON(){return{type:"FogExp2",name:this.name,color:this.color.getHex(),density:this.density}}}class df extends Ne{constructor(){super(),this.isScene=!0,this.type="Scene",this.background=null,this.environment=null,this.fog=null,this.backgroundBlurriness=0,this.backgroundIntensity=1,this.backgroundRotation=new ni,this.environmentIntensity=1,this.environmentRotation=new ni,this.overrideMaterial=null,typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}copy(t,e){return super.copy(t,e),t.background!==null&&(this.background=t.background.clone()),t.environment!==null&&(this.environment=t.environment.clone()),t.fog!==null&&(this.fog=t.fog.clone()),this.backgroundBlurriness=t.backgroundBlurriness,this.backgroundIntensity=t.backgroundIntensity,this.backgroundRotation.copy(t.backgroundRotation),this.environmentIntensity=t.environmentIntensity,this.environmentRotation.copy(t.environmentRotation),t.overrideMaterial!==null&&(this.overrideMaterial=t.overrideMaterial.clone()),this.matrixAutoUpdate=t.matrixAutoUpdate,this}toJSON(t){const e=super.toJSON(t);return this.fog!==null&&(e.object.fog=this.fog.toJSON()),this.backgroundBlurriness>0&&(e.object.backgroundBlurriness=this.backgroundBlurriness),this.backgroundIntensity!==1&&(e.object.backgroundIntensity=this.backgroundIntensity),e.object.backgroundRotation=this.backgroundRotation.toArray(),this.environmentIntensity!==1&&(e.object.environmentIntensity=this.environmentIntensity),e.object.environmentRotation=this.environmentRotation.toArray(),e}}const Vn=new O,li=new O,sa=new O,ci=new O,ps=new O,ms=new O,Ll=new O,ra=new O,oa=new O,aa=new O,la=new Be,ca=new Be,ha=new Be;class Wn{constructor(t=new O,e=new O,n=new O){this.a=t,this.b=e,this.c=n}static getNormal(t,e,n,s){s.subVectors(n,e),Vn.subVectors(t,e),s.cross(Vn);const r=s.lengthSq();return r>0?s.multiplyScalar(1/Math.sqrt(r)):s.set(0,0,0)}static getBarycoord(t,e,n,s,r){Vn.subVectors(s,e),li.subVectors(n,e),sa.subVectors(t,e);const o=Vn.dot(Vn),a=Vn.dot(li),l=Vn.dot(sa),c=li.dot(li),h=li.dot(sa),f=o*c-a*a;if(f===0)return r.set(0,0,0),null;const u=1/f,d=(c*l-a*h)*u,g=(o*h-a*l)*u;return r.set(1-d-g,g,d)}static containsPoint(t,e,n,s){return this.getBarycoord(t,e,n,s,ci)===null?!1:ci.x>=0&&ci.y>=0&&ci.x+ci.y<=1}static getInterpolation(t,e,n,s,r,o,a,l){return this.getBarycoord(t,e,n,s,ci)===null?(l.x=0,l.y=0,"z"in l&&(l.z=0),"w"in l&&(l.w=0),null):(l.setScalar(0),l.addScaledVector(r,ci.x),l.addScaledVector(o,ci.y),l.addScaledVector(a,ci.z),l)}static getInterpolatedAttribute(t,e,n,s,r,o){return la.setScalar(0),ca.setScalar(0),ha.setScalar(0),la.fromBufferAttribute(t,e),ca.fromBufferAttribute(t,n),ha.fromBufferAttribute(t,s),o.setScalar(0),o.addScaledVector(la,r.x),o.addScaledVector(ca,r.y),o.addScaledVector(ha,r.z),o}static isFrontFacing(t,e,n,s){return Vn.subVectors(n,e),li.subVectors(t,e),Vn.cross(li).dot(s)<0}set(t,e,n){return this.a.copy(t),this.b.copy(e),this.c.copy(n),this}setFromPointsAndIndices(t,e,n,s){return this.a.copy(t[e]),this.b.copy(t[n]),this.c.copy(t[s]),this}setFromAttributeAndIndices(t,e,n,s){return this.a.fromBufferAttribute(t,e),this.b.fromBufferAttribute(t,n),this.c.fromBufferAttribute(t,s),this}clone(){return new this.constructor().copy(this)}copy(t){return this.a.copy(t.a),this.b.copy(t.b),this.c.copy(t.c),this}getArea(){return Vn.subVectors(this.c,this.b),li.subVectors(this.a,this.b),Vn.cross(li).length()*.5}getMidpoint(t){return t.addVectors(this.a,this.b).add(this.c).multiplyScalar(1/3)}getNormal(t){return Wn.getNormal(this.a,this.b,this.c,t)}getPlane(t){return t.setFromCoplanarPoints(this.a,this.b,this.c)}getBarycoord(t,e){return Wn.getBarycoord(t,this.a,this.b,this.c,e)}getInterpolation(t,e,n,s,r){return Wn.getInterpolation(t,this.a,this.b,this.c,e,n,s,r)}containsPoint(t){return Wn.containsPoint(t,this.a,this.b,this.c)}isFrontFacing(t){return Wn.isFrontFacing(this.a,this.b,this.c,t)}intersectsBox(t){return t.intersectsTriangle(this)}closestPointToPoint(t,e){const n=this.a,s=this.b,r=this.c;let o,a;ps.subVectors(s,n),ms.subVectors(r,n),ra.subVectors(t,n);const l=ps.dot(ra),c=ms.dot(ra);if(l<=0&&c<=0)return e.copy(n);oa.subVectors(t,s);const h=ps.dot(oa),f=ms.dot(oa);if(h>=0&&f<=h)return e.copy(s);const u=l*f-h*c;if(u<=0&&l>=0&&h<=0)return o=l/(l-h),e.copy(n).addScaledVector(ps,o);aa.subVectors(t,r);const d=ps.dot(aa),g=ms.dot(aa);if(g>=0&&d<=g)return e.copy(r);const x=d*c-l*g;if(x<=0&&c>=0&&g<=0)return a=c/(c-g),e.copy(n).addScaledVector(ms,a);const p=h*g-d*f;if(p<=0&&f-h>=0&&d-g>=0)return Ll.subVectors(r,s),a=(f-h)/(f-h+(d-g)),e.copy(s).addScaledVector(Ll,a);const m=1/(p+x+u);return o=x*m,a=u*m,e.copy(n).addScaledVector(ps,o).addScaledVector(ms,a)}equals(t){return t.a.equals(this.a)&&t.b.equals(this.b)&&t.c.equals(this.c)}}class is{constructor(t=new O(1/0,1/0,1/0),e=new O(-1/0,-1/0,-1/0)){this.isBox3=!0,this.min=t,this.max=e}set(t,e){return this.min.copy(t),this.max.copy(e),this}setFromArray(t){this.makeEmpty();for(let e=0,n=t.length;e<n;e+=3)this.expandByPoint(Gn.fromArray(t,e));return this}setFromBufferAttribute(t){this.makeEmpty();for(let e=0,n=t.count;e<n;e++)this.expandByPoint(Gn.fromBufferAttribute(t,e));return this}setFromPoints(t){this.makeEmpty();for(let e=0,n=t.length;e<n;e++)this.expandByPoint(t[e]);return this}setFromCenterAndSize(t,e){const n=Gn.copy(e).multiplyScalar(.5);return this.min.copy(t).sub(n),this.max.copy(t).add(n),this}setFromObject(t,e=!1){return this.makeEmpty(),this.expandByObject(t,e)}clone(){return new this.constructor().copy(this)}copy(t){return this.min.copy(t.min),this.max.copy(t.max),this}makeEmpty(){return this.min.x=this.min.y=this.min.z=1/0,this.max.x=this.max.y=this.max.z=-1/0,this}isEmpty(){return this.max.x<this.min.x||this.max.y<this.min.y||this.max.z<this.min.z}getCenter(t){return this.isEmpty()?t.set(0,0,0):t.addVectors(this.min,this.max).multiplyScalar(.5)}getSize(t){return this.isEmpty()?t.set(0,0,0):t.subVectors(this.max,this.min)}expandByPoint(t){return this.min.min(t),this.max.max(t),this}expandByVector(t){return this.min.sub(t),this.max.add(t),this}expandByScalar(t){return this.min.addScalar(-t),this.max.addScalar(t),this}expandByObject(t,e=!1){t.updateWorldMatrix(!1,!1);const n=t.geometry;if(n!==void 0){const r=n.getAttribute("position");if(e===!0&&r!==void 0&&t.isInstancedMesh!==!0)for(let o=0,a=r.count;o<a;o++)t.isMesh===!0?t.getVertexPosition(o,Gn):Gn.fromBufferAttribute(r,o),Gn.applyMatrix4(t.matrixWorld),this.expandByPoint(Gn);else t.boundingBox!==void 0?(t.boundingBox===null&&t.computeBoundingBox(),zr.copy(t.boundingBox)):(n.boundingBox===null&&n.computeBoundingBox(),zr.copy(n.boundingBox)),zr.applyMatrix4(t.matrixWorld),this.union(zr)}const s=t.children;for(let r=0,o=s.length;r<o;r++)this.expandByObject(s[r],e);return this}containsPoint(t){return t.x>=this.min.x&&t.x<=this.max.x&&t.y>=this.min.y&&t.y<=this.max.y&&t.z>=this.min.z&&t.z<=this.max.z}containsBox(t){return this.min.x<=t.min.x&&t.max.x<=this.max.x&&this.min.y<=t.min.y&&t.max.y<=this.max.y&&this.min.z<=t.min.z&&t.max.z<=this.max.z}getParameter(t,e){return e.set((t.x-this.min.x)/(this.max.x-this.min.x),(t.y-this.min.y)/(this.max.y-this.min.y),(t.z-this.min.z)/(this.max.z-this.min.z))}intersectsBox(t){return t.max.x>=this.min.x&&t.min.x<=this.max.x&&t.max.y>=this.min.y&&t.min.y<=this.max.y&&t.max.z>=this.min.z&&t.min.z<=this.max.z}intersectsSphere(t){return this.clampPoint(t.center,Gn),Gn.distanceToSquared(t.center)<=t.radius*t.radius}intersectsPlane(t){let e,n;return t.normal.x>0?(e=t.normal.x*this.min.x,n=t.normal.x*this.max.x):(e=t.normal.x*this.max.x,n=t.normal.x*this.min.x),t.normal.y>0?(e+=t.normal.y*this.min.y,n+=t.normal.y*this.max.y):(e+=t.normal.y*this.max.y,n+=t.normal.y*this.min.y),t.normal.z>0?(e+=t.normal.z*this.min.z,n+=t.normal.z*this.max.z):(e+=t.normal.z*this.max.z,n+=t.normal.z*this.min.z),e<=-t.constant&&n>=-t.constant}intersectsTriangle(t){if(this.isEmpty())return!1;this.getCenter(Ks),Br.subVectors(this.max,Ks),gs.subVectors(t.a,Ks),xs.subVectors(t.b,Ks),_s.subVectors(t.c,Ks),Ei.subVectors(xs,gs),Ti.subVectors(_s,xs),ki.subVectors(gs,_s);let e=[0,-Ei.z,Ei.y,0,-Ti.z,Ti.y,0,-ki.z,ki.y,Ei.z,0,-Ei.x,Ti.z,0,-Ti.x,ki.z,0,-ki.x,-Ei.y,Ei.x,0,-Ti.y,Ti.x,0,-ki.y,ki.x,0];return!ua(e,gs,xs,_s,Br)||(e=[1,0,0,0,1,0,0,0,1],!ua(e,gs,xs,_s,Br))?!1:(kr.crossVectors(Ei,Ti),e=[kr.x,kr.y,kr.z],ua(e,gs,xs,_s,Br))}clampPoint(t,e){return e.copy(t).clamp(this.min,this.max)}distanceToPoint(t){return this.clampPoint(t,Gn).distanceTo(t)}getBoundingSphere(t){return this.isEmpty()?t.makeEmpty():(this.getCenter(t.center),t.radius=this.getSize(Gn).length()*.5),t}intersect(t){return this.min.max(t.min),this.max.min(t.max),this.isEmpty()&&this.makeEmpty(),this}union(t){return this.min.min(t.min),this.max.max(t.max),this}applyMatrix4(t){return this.isEmpty()?this:(hi[0].set(this.min.x,this.min.y,this.min.z).applyMatrix4(t),hi[1].set(this.min.x,this.min.y,this.max.z).applyMatrix4(t),hi[2].set(this.min.x,this.max.y,this.min.z).applyMatrix4(t),hi[3].set(this.min.x,this.max.y,this.max.z).applyMatrix4(t),hi[4].set(this.max.x,this.min.y,this.min.z).applyMatrix4(t),hi[5].set(this.max.x,this.min.y,this.max.z).applyMatrix4(t),hi[6].set(this.max.x,this.max.y,this.min.z).applyMatrix4(t),hi[7].set(this.max.x,this.max.y,this.max.z).applyMatrix4(t),this.setFromPoints(hi),this)}translate(t){return this.min.add(t),this.max.add(t),this}equals(t){return t.min.equals(this.min)&&t.max.equals(this.max)}toJSON(){return{min:this.min.toArray(),max:this.max.toArray()}}fromJSON(t){return this.min.fromArray(t.min),this.max.fromArray(t.max),this}}const hi=[new O,new O,new O,new O,new O,new O,new O,new O],Gn=new O,zr=new is,gs=new O,xs=new O,_s=new O,Ei=new O,Ti=new O,ki=new O,Ks=new O,Br=new O,kr=new O,Vi=new O;function ua(i,t,e,n,s){for(let r=0,o=i.length-3;r<=o;r+=3){Vi.fromArray(i,r);const a=s.x*Math.abs(Vi.x)+s.y*Math.abs(Vi.y)+s.z*Math.abs(Vi.z),l=t.dot(Vi),c=e.dot(Vi),h=n.dot(Vi);if(Math.max(-Math.max(l,c,h),Math.min(l,c,h))>a)return!1}return!0}const Xe=new O,Vr=new Tt;let pf=0;class wn{constructor(t,e,n=!1){if(Array.isArray(t))throw new TypeError("THREE.BufferAttribute: array should be a Typed Array.");this.isBufferAttribute=!0,Object.defineProperty(this,"id",{value:pf++}),this.name="",this.array=t,this.itemSize=e,this.count=t!==void 0?t.length/e:0,this.normalized=n,this.usage=xl,this.updateRanges=[],this.gpuType=Xn,this.version=0}onUploadCallback(){}set needsUpdate(t){t===!0&&this.version++}setUsage(t){return this.usage=t,this}addUpdateRange(t,e){this.updateRanges.push({start:t,count:e})}clearUpdateRanges(){this.updateRanges.length=0}copy(t){return this.name=t.name,this.array=new t.array.constructor(t.array),this.itemSize=t.itemSize,this.count=t.count,this.normalized=t.normalized,this.usage=t.usage,this.gpuType=t.gpuType,this}copyAt(t,e,n){t*=this.itemSize,n*=e.itemSize;for(let s=0,r=this.itemSize;s<r;s++)this.array[t+s]=e.array[n+s];return this}copyArray(t){return this.array.set(t),this}applyMatrix3(t){if(this.itemSize===2)for(let e=0,n=this.count;e<n;e++)Vr.fromBufferAttribute(this,e),Vr.applyMatrix3(t),this.setXY(e,Vr.x,Vr.y);else if(this.itemSize===3)for(let e=0,n=this.count;e<n;e++)Xe.fromBufferAttribute(this,e),Xe.applyMatrix3(t),this.setXYZ(e,Xe.x,Xe.y,Xe.z);return this}applyMatrix4(t){for(let e=0,n=this.count;e<n;e++)Xe.fromBufferAttribute(this,e),Xe.applyMatrix4(t),this.setXYZ(e,Xe.x,Xe.y,Xe.z);return this}applyNormalMatrix(t){for(let e=0,n=this.count;e<n;e++)Xe.fromBufferAttribute(this,e),Xe.applyNormalMatrix(t),this.setXYZ(e,Xe.x,Xe.y,Xe.z);return this}transformDirection(t){for(let e=0,n=this.count;e<n;e++)Xe.fromBufferAttribute(this,e),Xe.transformDirection(t),this.setXYZ(e,Xe.x,Xe.y,Xe.z);return this}set(t,e=0){return this.array.set(t,e),this}getComponent(t,e){let n=this.array[t*this.itemSize+e];return this.normalized&&(n=Ts(n,this.array)),n}setComponent(t,e,n){return this.normalized&&(n=pn(n,this.array)),this.array[t*this.itemSize+e]=n,this}getX(t){let e=this.array[t*this.itemSize];return this.normalized&&(e=Ts(e,this.array)),e}setX(t,e){return this.normalized&&(e=pn(e,this.array)),this.array[t*this.itemSize]=e,this}getY(t){let e=this.array[t*this.itemSize+1];return this.normalized&&(e=Ts(e,this.array)),e}setY(t,e){return this.normalized&&(e=pn(e,this.array)),this.array[t*this.itemSize+1]=e,this}getZ(t){let e=this.array[t*this.itemSize+2];return this.normalized&&(e=Ts(e,this.array)),e}setZ(t,e){return this.normalized&&(e=pn(e,this.array)),this.array[t*this.itemSize+2]=e,this}getW(t){let e=this.array[t*this.itemSize+3];return this.normalized&&(e=Ts(e,this.array)),e}setW(t,e){return this.normalized&&(e=pn(e,this.array)),this.array[t*this.itemSize+3]=e,this}setXY(t,e,n){return t*=this.itemSize,this.normalized&&(e=pn(e,this.array),n=pn(n,this.array)),this.array[t+0]=e,this.array[t+1]=n,this}setXYZ(t,e,n,s){return t*=this.itemSize,this.normalized&&(e=pn(e,this.array),n=pn(n,this.array),s=pn(s,this.array)),this.array[t+0]=e,this.array[t+1]=n,this.array[t+2]=s,this}setXYZW(t,e,n,s,r){return t*=this.itemSize,this.normalized&&(e=pn(e,this.array),n=pn(n,this.array),s=pn(s,this.array),r=pn(r,this.array)),this.array[t+0]=e,this.array[t+1]=n,this.array[t+2]=s,this.array[t+3]=r,this}onUpload(t){return this.onUploadCallback=t,this}clone(){return new this.constructor(this.array,this.itemSize).copy(this)}toJSON(){const t={itemSize:this.itemSize,type:this.array.constructor.name,array:Array.from(this.array),normalized:this.normalized};return this.name!==""&&(t.name=this.name),this.usage!==xl&&(t.usage=this.usage),t}}class ph extends wn{constructor(t,e,n){super(new Uint16Array(t),e,n)}}class mh extends wn{constructor(t,e,n){super(new Uint32Array(t),e,n)}}class $t extends wn{constructor(t,e,n){super(new Float32Array(t),e,n)}}const mf=new is,Js=new O,fa=new O;class ss{constructor(t=new O,e=-1){this.isSphere=!0,this.center=t,this.radius=e}set(t,e){return this.center.copy(t),this.radius=e,this}setFromPoints(t,e){const n=this.center;e!==void 0?n.copy(e):mf.setFromPoints(t).getCenter(n);let s=0;for(let r=0,o=t.length;r<o;r++)s=Math.max(s,n.distanceToSquared(t[r]));return this.radius=Math.sqrt(s),this}copy(t){return this.center.copy(t.center),this.radius=t.radius,this}isEmpty(){return this.radius<0}makeEmpty(){return this.center.set(0,0,0),this.radius=-1,this}containsPoint(t){return t.distanceToSquared(this.center)<=this.radius*this.radius}distanceToPoint(t){return t.distanceTo(this.center)-this.radius}intersectsSphere(t){const e=this.radius+t.radius;return t.center.distanceToSquared(this.center)<=e*e}intersectsBox(t){return t.intersectsSphere(this)}intersectsPlane(t){return Math.abs(t.distanceToPoint(this.center))<=this.radius}clampPoint(t,e){const n=this.center.distanceToSquared(t);return e.copy(t),n>this.radius*this.radius&&(e.sub(this.center).normalize(),e.multiplyScalar(this.radius).add(this.center)),e}getBoundingBox(t){return this.isEmpty()?(t.makeEmpty(),t):(t.set(this.center,this.center),t.expandByScalar(this.radius),t)}applyMatrix4(t){return this.center.applyMatrix4(t),this.radius=this.radius*t.getMaxScaleOnAxis(),this}translate(t){return this.center.add(t),this}expandByPoint(t){if(this.isEmpty())return this.center.copy(t),this.radius=0,this;Js.subVectors(t,this.center);const e=Js.lengthSq();if(e>this.radius*this.radius){const n=Math.sqrt(e),s=(n-this.radius)*.5;this.center.addScaledVector(Js,s/n),this.radius+=s}return this}union(t){return t.isEmpty()?this:this.isEmpty()?(this.copy(t),this):(this.center.equals(t.center)===!0?this.radius=Math.max(this.radius,t.radius):(fa.subVectors(t.center,this.center).setLength(t.radius),this.expandByPoint(Js.copy(t.center).add(fa)),this.expandByPoint(Js.copy(t.center).sub(fa))),this)}equals(t){return t.center.equals(this.center)&&t.radius===this.radius}clone(){return new this.constructor().copy(this)}toJSON(){return{radius:this.radius,center:this.center.toArray()}}fromJSON(t){return this.radius=t.radius,this.center.fromArray(t.center),this}}let gf=0;const Nn=new Ee,da=new Ne,vs=new O,Cn=new is,$s=new is,tn=new O;class _e extends es{constructor(){super(),this.isBufferGeometry=!0,Object.defineProperty(this,"id",{value:gf++}),this.uuid=ns(),this.name="",this.type="BufferGeometry",this.index=null,this.indirect=null,this.indirectOffset=0,this.attributes={},this.morphAttributes={},this.morphTargetsRelative=!1,this.groups=[],this.boundingBox=null,this.boundingSphere=null,this.drawRange={start:0,count:1/0},this.userData={}}getIndex(){return this.index}setIndex(t){return Array.isArray(t)?this.index=new(Iu(t)?mh:ph)(t,1):this.index=t,this}setIndirect(t,e=0){return this.indirect=t,this.indirectOffset=e,this}getIndirect(){return this.indirect}getAttribute(t){return this.attributes[t]}setAttribute(t,e){return this.attributes[t]=e,this}deleteAttribute(t){return delete this.attributes[t],this}hasAttribute(t){return this.attributes[t]!==void 0}addGroup(t,e,n=0){this.groups.push({start:t,count:e,materialIndex:n})}clearGroups(){this.groups=[]}setDrawRange(t,e){this.drawRange.start=t,this.drawRange.count=e}applyMatrix4(t){const e=this.attributes.position;e!==void 0&&(e.applyMatrix4(t),e.needsUpdate=!0);const n=this.attributes.normal;if(n!==void 0){const r=new de().getNormalMatrix(t);n.applyNormalMatrix(r),n.needsUpdate=!0}const s=this.attributes.tangent;return s!==void 0&&(s.transformDirection(t),s.needsUpdate=!0),this.boundingBox!==null&&this.computeBoundingBox(),this.boundingSphere!==null&&this.computeBoundingSphere(),this}applyQuaternion(t){return Nn.makeRotationFromQuaternion(t),this.applyMatrix4(Nn),this}rotateX(t){return Nn.makeRotationX(t),this.applyMatrix4(Nn),this}rotateY(t){return Nn.makeRotationY(t),this.applyMatrix4(Nn),this}rotateZ(t){return Nn.makeRotationZ(t),this.applyMatrix4(Nn),this}translate(t,e,n){return Nn.makeTranslation(t,e,n),this.applyMatrix4(Nn),this}scale(t,e,n){return Nn.makeScale(t,e,n),this.applyMatrix4(Nn),this}lookAt(t){return da.lookAt(t),da.updateMatrix(),this.applyMatrix4(da.matrix),this}center(){return this.computeBoundingBox(),this.boundingBox.getCenter(vs).negate(),this.translate(vs.x,vs.y,vs.z),this}setFromPoints(t){const e=this.getAttribute("position");if(e===void 0){const n=[];for(let s=0,r=t.length;s<r;s++){const o=t[s];n.push(o.x,o.y,o.z||0)}this.setAttribute("position",new $t(n,3))}else{const n=Math.min(t.length,e.count);for(let s=0;s<n;s++){const r=t[s];e.setXYZ(s,r.x,r.y,r.z||0)}t.length>e.count&&le("BufferGeometry: Buffer size too small for points data. Use .dispose() and create a new geometry."),e.needsUpdate=!0}return this}computeBoundingBox(){this.boundingBox===null&&(this.boundingBox=new is);const t=this.attributes.position,e=this.morphAttributes.position;if(t&&t.isGLBufferAttribute){Me("BufferGeometry.computeBoundingBox(): GLBufferAttribute requires a manual bounding box.",this),this.boundingBox.set(new O(-1/0,-1/0,-1/0),new O(1/0,1/0,1/0));return}if(t!==void 0){if(this.boundingBox.setFromBufferAttribute(t),e)for(let n=0,s=e.length;n<s;n++){const r=e[n];Cn.setFromBufferAttribute(r),this.morphTargetsRelative?(tn.addVectors(this.boundingBox.min,Cn.min),this.boundingBox.expandByPoint(tn),tn.addVectors(this.boundingBox.max,Cn.max),this.boundingBox.expandByPoint(tn)):(this.boundingBox.expandByPoint(Cn.min),this.boundingBox.expandByPoint(Cn.max))}}else this.boundingBox.makeEmpty();(isNaN(this.boundingBox.min.x)||isNaN(this.boundingBox.min.y)||isNaN(this.boundingBox.min.z))&&Me('BufferGeometry.computeBoundingBox(): Computed min/max have NaN values. The "position" attribute is likely to have NaN values.',this)}computeBoundingSphere(){this.boundingSphere===null&&(this.boundingSphere=new ss);const t=this.attributes.position,e=this.morphAttributes.position;if(t&&t.isGLBufferAttribute){Me("BufferGeometry.computeBoundingSphere(): GLBufferAttribute requires a manual bounding sphere.",this),this.boundingSphere.set(new O,1/0);return}if(t){const n=this.boundingSphere.center;if(Cn.setFromBufferAttribute(t),e)for(let r=0,o=e.length;r<o;r++){const a=e[r];$s.setFromBufferAttribute(a),this.morphTargetsRelative?(tn.addVectors(Cn.min,$s.min),Cn.expandByPoint(tn),tn.addVectors(Cn.max,$s.max),Cn.expandByPoint(tn)):(Cn.expandByPoint($s.min),Cn.expandByPoint($s.max))}Cn.getCenter(n);let s=0;for(let r=0,o=t.count;r<o;r++)tn.fromBufferAttribute(t,r),s=Math.max(s,n.distanceToSquared(tn));if(e)for(let r=0,o=e.length;r<o;r++){const a=e[r],l=this.morphTargetsRelative;for(let c=0,h=a.count;c<h;c++)tn.fromBufferAttribute(a,c),l&&(vs.fromBufferAttribute(t,c),tn.add(vs)),s=Math.max(s,n.distanceToSquared(tn))}this.boundingSphere.radius=Math.sqrt(s),isNaN(this.boundingSphere.radius)&&Me('BufferGeometry.computeBoundingSphere(): Computed radius is NaN. The "position" attribute is likely to have NaN values.',this)}}computeTangents(){const t=this.index,e=this.attributes;if(t===null||e.position===void 0||e.normal===void 0||e.uv===void 0){Me("BufferGeometry: .computeTangents() failed. Missing required attributes (index, position, normal or uv)");return}const n=e.position,s=e.normal,r=e.uv;this.hasAttribute("tangent")===!1&&this.setAttribute("tangent",new wn(new Float32Array(4*n.count),4));const o=this.getAttribute("tangent"),a=[],l=[];for(let v=0;v<n.count;v++)a[v]=new O,l[v]=new O;const c=new O,h=new O,f=new O,u=new Tt,d=new Tt,g=new Tt,x=new O,p=new O;function m(v,b,F){c.fromBufferAttribute(n,v),h.fromBufferAttribute(n,b),f.fromBufferAttribute(n,F),u.fromBufferAttribute(r,v),d.fromBufferAttribute(r,b),g.fromBufferAttribute(r,F),h.sub(c),f.sub(c),d.sub(u),g.sub(u);const P=1/(d.x*g.y-g.x*d.y);isFinite(P)&&(x.copy(h).multiplyScalar(g.y).addScaledVector(f,-d.y).multiplyScalar(P),p.copy(f).multiplyScalar(d.x).addScaledVector(h,-g.x).multiplyScalar(P),a[v].add(x),a[b].add(x),a[F].add(x),l[v].add(p),l[b].add(p),l[F].add(p))}let _=this.groups;_.length===0&&(_=[{start:0,count:t.count}]);for(let v=0,b=_.length;v<b;++v){const F=_[v],P=F.start,D=F.count;for(let k=P,V=P+D;k<V;k+=3)m(t.getX(k+0),t.getX(k+1),t.getX(k+2))}const M=new O,y=new O,T=new O,A=new O;function C(v){T.fromBufferAttribute(s,v),A.copy(T);const b=a[v];M.copy(b),M.sub(T.multiplyScalar(T.dot(b))).normalize(),y.crossVectors(A,b);const P=y.dot(l[v])<0?-1:1;o.setXYZW(v,M.x,M.y,M.z,P)}for(let v=0,b=_.length;v<b;++v){const F=_[v],P=F.start,D=F.count;for(let k=P,V=P+D;k<V;k+=3)C(t.getX(k+0)),C(t.getX(k+1)),C(t.getX(k+2))}}computeVertexNormals(){const t=this.index,e=this.getAttribute("position");if(e!==void 0){let n=this.getAttribute("normal");if(n===void 0)n=new wn(new Float32Array(e.count*3),3),this.setAttribute("normal",n);else for(let u=0,d=n.count;u<d;u++)n.setXYZ(u,0,0,0);const s=new O,r=new O,o=new O,a=new O,l=new O,c=new O,h=new O,f=new O;if(t)for(let u=0,d=t.count;u<d;u+=3){const g=t.getX(u+0),x=t.getX(u+1),p=t.getX(u+2);s.fromBufferAttribute(e,g),r.fromBufferAttribute(e,x),o.fromBufferAttribute(e,p),h.subVectors(o,r),f.subVectors(s,r),h.cross(f),a.fromBufferAttribute(n,g),l.fromBufferAttribute(n,x),c.fromBufferAttribute(n,p),a.add(h),l.add(h),c.add(h),n.setXYZ(g,a.x,a.y,a.z),n.setXYZ(x,l.x,l.y,l.z),n.setXYZ(p,c.x,c.y,c.z)}else for(let u=0,d=e.count;u<d;u+=3)s.fromBufferAttribute(e,u+0),r.fromBufferAttribute(e,u+1),o.fromBufferAttribute(e,u+2),h.subVectors(o,r),f.subVectors(s,r),h.cross(f),n.setXYZ(u+0,h.x,h.y,h.z),n.setXYZ(u+1,h.x,h.y,h.z),n.setXYZ(u+2,h.x,h.y,h.z);this.normalizeNormals(),n.needsUpdate=!0}}normalizeNormals(){const t=this.attributes.normal;for(let e=0,n=t.count;e<n;e++)tn.fromBufferAttribute(t,e),tn.normalize(),t.setXYZ(e,tn.x,tn.y,tn.z)}toNonIndexed(){function t(a,l){const c=a.array,h=a.itemSize,f=a.normalized,u=new c.constructor(l.length*h);let d=0,g=0;for(let x=0,p=l.length;x<p;x++){a.isInterleavedBufferAttribute?d=l[x]*a.data.stride+a.offset:d=l[x]*h;for(let m=0;m<h;m++)u[g++]=c[d++]}return new wn(u,h,f)}if(this.index===null)return le("BufferGeometry.toNonIndexed(): BufferGeometry is already non-indexed."),this;const e=new _e,n=this.index.array,s=this.attributes;for(const a in s){const l=s[a],c=t(l,n);e.setAttribute(a,c)}const r=this.morphAttributes;for(const a in r){const l=[],c=r[a];for(let h=0,f=c.length;h<f;h++){const u=c[h],d=t(u,n);l.push(d)}e.morphAttributes[a]=l}e.morphTargetsRelative=this.morphTargetsRelative;const o=this.groups;for(let a=0,l=o.length;a<l;a++){const c=o[a];e.addGroup(c.start,c.count,c.materialIndex)}return e}toJSON(){const t={metadata:{version:4.7,type:"BufferGeometry",generator:"BufferGeometry.toJSON"}};if(t.uuid=this.uuid,t.type=this.type,this.name!==""&&(t.name=this.name),Object.keys(this.userData).length>0&&(t.userData=this.userData),this.parameters!==void 0){const l=this.parameters;for(const c in l)l[c]!==void 0&&(t[c]=l[c]);return t}t.data={attributes:{}};const e=this.index;e!==null&&(t.data.index={type:e.array.constructor.name,array:Array.prototype.slice.call(e.array)});const n=this.attributes;for(const l in n){const c=n[l];t.data.attributes[l]=c.toJSON(t.data)}const s={};let r=!1;for(const l in this.morphAttributes){const c=this.morphAttributes[l],h=[];for(let f=0,u=c.length;f<u;f++){const d=c[f];h.push(d.toJSON(t.data))}h.length>0&&(s[l]=h,r=!0)}r&&(t.data.morphAttributes=s,t.data.morphTargetsRelative=this.morphTargetsRelative);const o=this.groups;o.length>0&&(t.data.groups=JSON.parse(JSON.stringify(o)));const a=this.boundingSphere;return a!==null&&(t.data.boundingSphere=a.toJSON()),t}clone(){return new this.constructor().copy(this)}copy(t){this.index=null,this.attributes={},this.morphAttributes={},this.groups=[],this.boundingBox=null,this.boundingSphere=null;const e={};this.name=t.name;const n=t.index;n!==null&&this.setIndex(n.clone());const s=t.attributes;for(const c in s){const h=s[c];this.setAttribute(c,h.clone(e))}const r=t.morphAttributes;for(const c in r){const h=[],f=r[c];for(let u=0,d=f.length;u<d;u++)h.push(f[u].clone(e));this.morphAttributes[c]=h}this.morphTargetsRelative=t.morphTargetsRelative;const o=t.groups;for(let c=0,h=o.length;c<h;c++){const f=o[c];this.addGroup(f.start,f.count,f.materialIndex)}const a=t.boundingBox;a!==null&&(this.boundingBox=a.clone());const l=t.boundingSphere;return l!==null&&(this.boundingSphere=l.clone()),this.drawRange.start=t.drawRange.start,this.drawRange.count=t.drawRange.count,this.userData=t.userData,this}dispose(){this.dispatchEvent({type:"dispose"})}}let xf=0;class rs extends es{constructor(){super(),this.isMaterial=!0,Object.defineProperty(this,"id",{value:xf++}),this.uuid=ns(),this.name="",this.type="Material",this.blending=Ps,this.side=Oi,this.vertexColors=!1,this.opacity=1,this.transparent=!1,this.alphaHash=!1,this.blendSrc=za,this.blendDst=Ba,this.blendEquation=Yi,this.blendSrcAlpha=null,this.blendDstAlpha=null,this.blendEquationAlpha=null,this.blendColor=new oe(0,0,0),this.blendAlpha=0,this.depthFunc=Ns,this.depthTest=!0,this.depthWrite=!0,this.stencilWriteMask=255,this.stencilFunc=gl,this.stencilRef=0,this.stencilFuncMask=255,this.stencilFail=cs,this.stencilZFail=cs,this.stencilZPass=cs,this.stencilWrite=!1,this.clippingPlanes=null,this.clipIntersection=!1,this.clipShadows=!1,this.shadowSide=null,this.colorWrite=!0,this.precision=null,this.polygonOffset=!1,this.polygonOffsetFactor=0,this.polygonOffsetUnits=0,this.dithering=!1,this.alphaToCoverage=!1,this.premultipliedAlpha=!1,this.forceSinglePass=!1,this.allowOverride=!0,this.visible=!0,this.toneMapped=!0,this.userData={},this.version=0,this._alphaTest=0}get alphaTest(){return this._alphaTest}set alphaTest(t){this._alphaTest>0!=t>0&&this.version++,this._alphaTest=t}onBeforeRender(){}onBeforeCompile(){}customProgramCacheKey(){return this.onBeforeCompile.toString()}setValues(t){if(t!==void 0)for(const e in t){const n=t[e];if(n===void 0){le(`Material: parameter '${e}' has value of undefined.`);continue}const s=this[e];if(s===void 0){le(`Material: '${e}' is not a property of THREE.${this.type}.`);continue}s&&s.isColor?s.set(n):s&&s.isVector3&&n&&n.isVector3?s.copy(n):this[e]=n}}toJSON(t){const e=t===void 0||typeof t=="string";e&&(t={textures:{},images:{}});const n={metadata:{version:4.7,type:"Material",generator:"Material.toJSON"}};n.uuid=this.uuid,n.type=this.type,this.name!==""&&(n.name=this.name),this.color&&this.color.isColor&&(n.color=this.color.getHex()),this.roughness!==void 0&&(n.roughness=this.roughness),this.metalness!==void 0&&(n.metalness=this.metalness),this.sheen!==void 0&&(n.sheen=this.sheen),this.sheenColor&&this.sheenColor.isColor&&(n.sheenColor=this.sheenColor.getHex()),this.sheenRoughness!==void 0&&(n.sheenRoughness=this.sheenRoughness),this.emissive&&this.emissive.isColor&&(n.emissive=this.emissive.getHex()),this.emissiveIntensity!==void 0&&this.emissiveIntensity!==1&&(n.emissiveIntensity=this.emissiveIntensity),this.specular&&this.specular.isColor&&(n.specular=this.specular.getHex()),this.specularIntensity!==void 0&&(n.specularIntensity=this.specularIntensity),this.specularColor&&this.specularColor.isColor&&(n.specularColor=this.specularColor.getHex()),this.shininess!==void 0&&(n.shininess=this.shininess),this.clearcoat!==void 0&&(n.clearcoat=this.clearcoat),this.clearcoatRoughness!==void 0&&(n.clearcoatRoughness=this.clearcoatRoughness),this.clearcoatMap&&this.clearcoatMap.isTexture&&(n.clearcoatMap=this.clearcoatMap.toJSON(t).uuid),this.clearcoatRoughnessMap&&this.clearcoatRoughnessMap.isTexture&&(n.clearcoatRoughnessMap=this.clearcoatRoughnessMap.toJSON(t).uuid),this.clearcoatNormalMap&&this.clearcoatNormalMap.isTexture&&(n.clearcoatNormalMap=this.clearcoatNormalMap.toJSON(t).uuid,n.clearcoatNormalScale=this.clearcoatNormalScale.toArray()),this.sheenColorMap&&this.sheenColorMap.isTexture&&(n.sheenColorMap=this.sheenColorMap.toJSON(t).uuid),this.sheenRoughnessMap&&this.sheenRoughnessMap.isTexture&&(n.sheenRoughnessMap=this.sheenRoughnessMap.toJSON(t).uuid),this.dispersion!==void 0&&(n.dispersion=this.dispersion),this.iridescence!==void 0&&(n.iridescence=this.iridescence),this.iridescenceIOR!==void 0&&(n.iridescenceIOR=this.iridescenceIOR),this.iridescenceThicknessRange!==void 0&&(n.iridescenceThicknessRange=this.iridescenceThicknessRange),this.iridescenceMap&&this.iridescenceMap.isTexture&&(n.iridescenceMap=this.iridescenceMap.toJSON(t).uuid),this.iridescenceThicknessMap&&this.iridescenceThicknessMap.isTexture&&(n.iridescenceThicknessMap=this.iridescenceThicknessMap.toJSON(t).uuid),this.anisotropy!==void 0&&(n.anisotropy=this.anisotropy),this.anisotropyRotation!==void 0&&(n.anisotropyRotation=this.anisotropyRotation),this.anisotropyMap&&this.anisotropyMap.isTexture&&(n.anisotropyMap=this.anisotropyMap.toJSON(t).uuid),this.map&&this.map.isTexture&&(n.map=this.map.toJSON(t).uuid),this.matcap&&this.matcap.isTexture&&(n.matcap=this.matcap.toJSON(t).uuid),this.alphaMap&&this.alphaMap.isTexture&&(n.alphaMap=this.alphaMap.toJSON(t).uuid),this.lightMap&&this.lightMap.isTexture&&(n.lightMap=this.lightMap.toJSON(t).uuid,n.lightMapIntensity=this.lightMapIntensity),this.aoMap&&this.aoMap.isTexture&&(n.aoMap=this.aoMap.toJSON(t).uuid,n.aoMapIntensity=this.aoMapIntensity),this.bumpMap&&this.bumpMap.isTexture&&(n.bumpMap=this.bumpMap.toJSON(t).uuid,n.bumpScale=this.bumpScale),this.normalMap&&this.normalMap.isTexture&&(n.normalMap=this.normalMap.toJSON(t).uuid,n.normalMapType=this.normalMapType,n.normalScale=this.normalScale.toArray()),this.displacementMap&&this.displacementMap.isTexture&&(n.displacementMap=this.displacementMap.toJSON(t).uuid,n.displacementScale=this.displacementScale,n.displacementBias=this.displacementBias),this.roughnessMap&&this.roughnessMap.isTexture&&(n.roughnessMap=this.roughnessMap.toJSON(t).uuid),this.metalnessMap&&this.metalnessMap.isTexture&&(n.metalnessMap=this.metalnessMap.toJSON(t).uuid),this.emissiveMap&&this.emissiveMap.isTexture&&(n.emissiveMap=this.emissiveMap.toJSON(t).uuid),this.specularMap&&this.specularMap.isTexture&&(n.specularMap=this.specularMap.toJSON(t).uuid),this.specularIntensityMap&&this.specularIntensityMap.isTexture&&(n.specularIntensityMap=this.specularIntensityMap.toJSON(t).uuid),this.specularColorMap&&this.specularColorMap.isTexture&&(n.specularColorMap=this.specularColorMap.toJSON(t).uuid),this.envMap&&this.envMap.isTexture&&(n.envMap=this.envMap.toJSON(t).uuid,this.combine!==void 0&&(n.combine=this.combine)),this.envMapRotation!==void 0&&(n.envMapRotation=this.envMapRotation.toArray()),this.envMapIntensity!==void 0&&(n.envMapIntensity=this.envMapIntensity),this.reflectivity!==void 0&&(n.reflectivity=this.reflectivity),this.refractionRatio!==void 0&&(n.refractionRatio=this.refractionRatio),this.gradientMap&&this.gradientMap.isTexture&&(n.gradientMap=this.gradientMap.toJSON(t).uuid),this.transmission!==void 0&&(n.transmission=this.transmission),this.transmissionMap&&this.transmissionMap.isTexture&&(n.transmissionMap=this.transmissionMap.toJSON(t).uuid),this.thickness!==void 0&&(n.thickness=this.thickness),this.thicknessMap&&this.thicknessMap.isTexture&&(n.thicknessMap=this.thicknessMap.toJSON(t).uuid),this.attenuationDistance!==void 0&&this.attenuationDistance!==1/0&&(n.attenuationDistance=this.attenuationDistance),this.attenuationColor!==void 0&&(n.attenuationColor=this.attenuationColor.getHex()),this.size!==void 0&&(n.size=this.size),this.shadowSide!==null&&(n.shadowSide=this.shadowSide),this.sizeAttenuation!==void 0&&(n.sizeAttenuation=this.sizeAttenuation),this.blending!==Ps&&(n.blending=this.blending),this.side!==Oi&&(n.side=this.side),this.vertexColors===!0&&(n.vertexColors=!0),this.opacity<1&&(n.opacity=this.opacity),this.transparent===!0&&(n.transparent=!0),this.blendSrc!==za&&(n.blendSrc=this.blendSrc),this.blendDst!==Ba&&(n.blendDst=this.blendDst),this.blendEquation!==Yi&&(n.blendEquation=this.blendEquation),this.blendSrcAlpha!==null&&(n.blendSrcAlpha=this.blendSrcAlpha),this.blendDstAlpha!==null&&(n.blendDstAlpha=this.blendDstAlpha),this.blendEquationAlpha!==null&&(n.blendEquationAlpha=this.blendEquationAlpha),this.blendColor&&this.blendColor.isColor&&(n.blendColor=this.blendColor.getHex()),this.blendAlpha!==0&&(n.blendAlpha=this.blendAlpha),this.depthFunc!==Ns&&(n.depthFunc=this.depthFunc),this.depthTest===!1&&(n.depthTest=this.depthTest),this.depthWrite===!1&&(n.depthWrite=this.depthWrite),this.colorWrite===!1&&(n.colorWrite=this.colorWrite),this.stencilWriteMask!==255&&(n.stencilWriteMask=this.stencilWriteMask),this.stencilFunc!==gl&&(n.stencilFunc=this.stencilFunc),this.stencilRef!==0&&(n.stencilRef=this.stencilRef),this.stencilFuncMask!==255&&(n.stencilFuncMask=this.stencilFuncMask),this.stencilFail!==cs&&(n.stencilFail=this.stencilFail),this.stencilZFail!==cs&&(n.stencilZFail=this.stencilZFail),this.stencilZPass!==cs&&(n.stencilZPass=this.stencilZPass),this.stencilWrite===!0&&(n.stencilWrite=this.stencilWrite),this.rotation!==void 0&&this.rotation!==0&&(n.rotation=this.rotation),this.polygonOffset===!0&&(n.polygonOffset=!0),this.polygonOffsetFactor!==0&&(n.polygonOffsetFactor=this.polygonOffsetFactor),this.polygonOffsetUnits!==0&&(n.polygonOffsetUnits=this.polygonOffsetUnits),this.linewidth!==void 0&&this.linewidth!==1&&(n.linewidth=this.linewidth),this.dashSize!==void 0&&(n.dashSize=this.dashSize),this.gapSize!==void 0&&(n.gapSize=this.gapSize),this.scale!==void 0&&(n.scale=this.scale),this.dithering===!0&&(n.dithering=!0),this.alphaTest>0&&(n.alphaTest=this.alphaTest),this.alphaHash===!0&&(n.alphaHash=!0),this.alphaToCoverage===!0&&(n.alphaToCoverage=!0),this.premultipliedAlpha===!0&&(n.premultipliedAlpha=!0),this.forceSinglePass===!0&&(n.forceSinglePass=!0),this.allowOverride===!1&&(n.allowOverride=!1),this.wireframe===!0&&(n.wireframe=!0),this.wireframeLinewidth>1&&(n.wireframeLinewidth=this.wireframeLinewidth),this.wireframeLinecap!=="round"&&(n.wireframeLinecap=this.wireframeLinecap),this.wireframeLinejoin!=="round"&&(n.wireframeLinejoin=this.wireframeLinejoin),this.flatShading===!0&&(n.flatShading=!0),this.visible===!1&&(n.visible=!1),this.toneMapped===!1&&(n.toneMapped=!1),this.fog===!1&&(n.fog=!1),Object.keys(this.userData).length>0&&(n.userData=this.userData);function s(r){const o=[];for(const a in r){const l=r[a];delete l.metadata,o.push(l)}return o}if(e){const r=s(t.textures),o=s(t.images);r.length>0&&(n.textures=r),o.length>0&&(n.images=o)}return n}clone(){return new this.constructor().copy(this)}copy(t){this.name=t.name,this.blending=t.blending,this.side=t.side,this.vertexColors=t.vertexColors,this.opacity=t.opacity,this.transparent=t.transparent,this.blendSrc=t.blendSrc,this.blendDst=t.blendDst,this.blendEquation=t.blendEquation,this.blendSrcAlpha=t.blendSrcAlpha,this.blendDstAlpha=t.blendDstAlpha,this.blendEquationAlpha=t.blendEquationAlpha,this.blendColor.copy(t.blendColor),this.blendAlpha=t.blendAlpha,this.depthFunc=t.depthFunc,this.depthTest=t.depthTest,this.depthWrite=t.depthWrite,this.stencilWriteMask=t.stencilWriteMask,this.stencilFunc=t.stencilFunc,this.stencilRef=t.stencilRef,this.stencilFuncMask=t.stencilFuncMask,this.stencilFail=t.stencilFail,this.stencilZFail=t.stencilZFail,this.stencilZPass=t.stencilZPass,this.stencilWrite=t.stencilWrite;const e=t.clippingPlanes;let n=null;if(e!==null){const s=e.length;n=new Array(s);for(let r=0;r!==s;++r)n[r]=e[r].clone()}return this.clippingPlanes=n,this.clipIntersection=t.clipIntersection,this.clipShadows=t.clipShadows,this.shadowSide=t.shadowSide,this.colorWrite=t.colorWrite,this.precision=t.precision,this.polygonOffset=t.polygonOffset,this.polygonOffsetFactor=t.polygonOffsetFactor,this.polygonOffsetUnits=t.polygonOffsetUnits,this.dithering=t.dithering,this.alphaTest=t.alphaTest,this.alphaHash=t.alphaHash,this.alphaToCoverage=t.alphaToCoverage,this.premultipliedAlpha=t.premultipliedAlpha,this.forceSinglePass=t.forceSinglePass,this.allowOverride=t.allowOverride,this.visible=t.visible,this.toneMapped=t.toneMapped,this.userData=JSON.parse(JSON.stringify(t.userData)),this}dispose(){this.dispatchEvent({type:"dispose"})}set needsUpdate(t){t===!0&&this.version++}}const ui=new O,pa=new O,Gr=new O,Ai=new O,ma=new O,Hr=new O,ga=new O;class Vo{constructor(t=new O,e=new O(0,0,-1)){this.origin=t,this.direction=e}set(t,e){return this.origin.copy(t),this.direction.copy(e),this}copy(t){return this.origin.copy(t.origin),this.direction.copy(t.direction),this}at(t,e){return e.copy(this.origin).addScaledVector(this.direction,t)}lookAt(t){return this.direction.copy(t).sub(this.origin).normalize(),this}recast(t){return this.origin.copy(this.at(t,ui)),this}closestPointToPoint(t,e){e.subVectors(t,this.origin);const n=e.dot(this.direction);return n<0?e.copy(this.origin):e.copy(this.origin).addScaledVector(this.direction,n)}distanceToPoint(t){return Math.sqrt(this.distanceSqToPoint(t))}distanceSqToPoint(t){const e=ui.subVectors(t,this.origin).dot(this.direction);return e<0?this.origin.distanceToSquared(t):(ui.copy(this.origin).addScaledVector(this.direction,e),ui.distanceToSquared(t))}distanceSqToSegment(t,e,n,s){pa.copy(t).add(e).multiplyScalar(.5),Gr.copy(e).sub(t).normalize(),Ai.copy(this.origin).sub(pa);const r=t.distanceTo(e)*.5,o=-this.direction.dot(Gr),a=Ai.dot(this.direction),l=-Ai.dot(Gr),c=Ai.lengthSq(),h=Math.abs(1-o*o);let f,u,d,g;if(h>0)if(f=o*l-a,u=o*a-l,g=r*h,f>=0)if(u>=-g)if(u<=g){const x=1/h;f*=x,u*=x,d=f*(f+o*u+2*a)+u*(o*f+u+2*l)+c}else u=r,f=Math.max(0,-(o*u+a)),d=-f*f+u*(u+2*l)+c;else u=-r,f=Math.max(0,-(o*u+a)),d=-f*f+u*(u+2*l)+c;else u<=-g?(f=Math.max(0,-(-o*r+a)),u=f>0?-r:Math.min(Math.max(-r,-l),r),d=-f*f+u*(u+2*l)+c):u<=g?(f=0,u=Math.min(Math.max(-r,-l),r),d=u*(u+2*l)+c):(f=Math.max(0,-(o*r+a)),u=f>0?r:Math.min(Math.max(-r,-l),r),d=-f*f+u*(u+2*l)+c);else u=o>0?-r:r,f=Math.max(0,-(o*u+a)),d=-f*f+u*(u+2*l)+c;return n&&n.copy(this.origin).addScaledVector(this.direction,f),s&&s.copy(pa).addScaledVector(Gr,u),d}intersectSphere(t,e){ui.subVectors(t.center,this.origin);const n=ui.dot(this.direction),s=ui.dot(ui)-n*n,r=t.radius*t.radius;if(s>r)return null;const o=Math.sqrt(r-s),a=n-o,l=n+o;return l<0?null:a<0?this.at(l,e):this.at(a,e)}intersectsSphere(t){return t.radius<0?!1:this.distanceSqToPoint(t.center)<=t.radius*t.radius}distanceToPlane(t){const e=t.normal.dot(this.direction);if(e===0)return t.distanceToPoint(this.origin)===0?0:null;const n=-(this.origin.dot(t.normal)+t.constant)/e;return n>=0?n:null}intersectPlane(t,e){const n=this.distanceToPlane(t);return n===null?null:this.at(n,e)}intersectsPlane(t){const e=t.distanceToPoint(this.origin);return e===0||t.normal.dot(this.direction)*e<0}intersectBox(t,e){let n,s,r,o,a,l;const c=1/this.direction.x,h=1/this.direction.y,f=1/this.direction.z,u=this.origin;return c>=0?(n=(t.min.x-u.x)*c,s=(t.max.x-u.x)*c):(n=(t.max.x-u.x)*c,s=(t.min.x-u.x)*c),h>=0?(r=(t.min.y-u.y)*h,o=(t.max.y-u.y)*h):(r=(t.max.y-u.y)*h,o=(t.min.y-u.y)*h),n>o||r>s||((r>n||isNaN(n))&&(n=r),(o<s||isNaN(s))&&(s=o),f>=0?(a=(t.min.z-u.z)*f,l=(t.max.z-u.z)*f):(a=(t.max.z-u.z)*f,l=(t.min.z-u.z)*f),n>l||a>s)||((a>n||n!==n)&&(n=a),(l<s||s!==s)&&(s=l),s<0)?null:this.at(n>=0?n:s,e)}intersectsBox(t){return this.intersectBox(t,ui)!==null}intersectTriangle(t,e,n,s,r){ma.subVectors(e,t),Hr.subVectors(n,t),ga.crossVectors(ma,Hr);let o=this.direction.dot(ga),a;if(o>0){if(s)return null;a=1}else if(o<0)a=-1,o=-o;else return null;Ai.subVectors(this.origin,t);const l=a*this.direction.dot(Hr.crossVectors(Ai,Hr));if(l<0)return null;const c=a*this.direction.dot(ma.cross(Ai));if(c<0||l+c>o)return null;const h=-a*Ai.dot(ga);return h<0?null:this.at(h/o,r)}applyMatrix4(t){return this.origin.applyMatrix4(t),this.direction.transformDirection(t),this}equals(t){return t.origin.equals(this.origin)&&t.direction.equals(this.direction)}clone(){return new this.constructor().copy(this)}}class Bs extends rs{constructor(t){super(),this.isMeshBasicMaterial=!0,this.type="MeshBasicMaterial",this.color=new oe(16777215),this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.specularMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new ni,this.combine=Zc,this.reflectivity=1,this.refractionRatio=.98,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap="round",this.wireframeLinejoin="round",this.fog=!0,this.setValues(t)}copy(t){return super.copy(t),this.color.copy(t.color),this.map=t.map,this.lightMap=t.lightMap,this.lightMapIntensity=t.lightMapIntensity,this.aoMap=t.aoMap,this.aoMapIntensity=t.aoMapIntensity,this.specularMap=t.specularMap,this.alphaMap=t.alphaMap,this.envMap=t.envMap,this.envMapRotation.copy(t.envMapRotation),this.combine=t.combine,this.reflectivity=t.reflectivity,this.refractionRatio=t.refractionRatio,this.wireframe=t.wireframe,this.wireframeLinewidth=t.wireframeLinewidth,this.wireframeLinecap=t.wireframeLinecap,this.wireframeLinejoin=t.wireframeLinejoin,this.fog=t.fog,this}}const Il=new Ee,Gi=new Vo,Wr=new ss,Ul=new O,Xr=new O,qr=new O,Yr=new O,xa=new O,jr=new O,Nl=new O,Zr=new O;class xe extends Ne{constructor(t=new _e,e=new Bs){super(),this.isMesh=!0,this.type="Mesh",this.geometry=t,this.material=e,this.morphTargetDictionary=void 0,this.morphTargetInfluences=void 0,this.count=1,this.updateMorphTargets()}copy(t,e){return super.copy(t,e),t.morphTargetInfluences!==void 0&&(this.morphTargetInfluences=t.morphTargetInfluences.slice()),t.morphTargetDictionary!==void 0&&(this.morphTargetDictionary=Object.assign({},t.morphTargetDictionary)),this.material=Array.isArray(t.material)?t.material.slice():t.material,this.geometry=t.geometry,this}updateMorphTargets(){const e=this.geometry.morphAttributes,n=Object.keys(e);if(n.length>0){const s=e[n[0]];if(s!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let r=0,o=s.length;r<o;r++){const a=s[r].name||String(r);this.morphTargetInfluences.push(0),this.morphTargetDictionary[a]=r}}}}getVertexPosition(t,e){const n=this.geometry,s=n.attributes.position,r=n.morphAttributes.position,o=n.morphTargetsRelative;e.fromBufferAttribute(s,t);const a=this.morphTargetInfluences;if(r&&a){jr.set(0,0,0);for(let l=0,c=r.length;l<c;l++){const h=a[l],f=r[l];h!==0&&(xa.fromBufferAttribute(f,t),o?jr.addScaledVector(xa,h):jr.addScaledVector(xa.sub(e),h))}e.add(jr)}return e}raycast(t,e){const n=this.geometry,s=this.material,r=this.matrixWorld;s!==void 0&&(n.boundingSphere===null&&n.computeBoundingSphere(),Wr.copy(n.boundingSphere),Wr.applyMatrix4(r),Gi.copy(t.ray).recast(t.near),!(Wr.containsPoint(Gi.origin)===!1&&(Gi.intersectSphere(Wr,Ul)===null||Gi.origin.distanceToSquared(Ul)>(t.far-t.near)**2))&&(Il.copy(r).invert(),Gi.copy(t.ray).applyMatrix4(Il),!(n.boundingBox!==null&&Gi.intersectsBox(n.boundingBox)===!1)&&this._computeIntersections(t,e,Gi)))}_computeIntersections(t,e,n){let s;const r=this.geometry,o=this.material,a=r.index,l=r.attributes.position,c=r.attributes.uv,h=r.attributes.uv1,f=r.attributes.normal,u=r.groups,d=r.drawRange;if(a!==null)if(Array.isArray(o))for(let g=0,x=u.length;g<x;g++){const p=u[g],m=o[p.materialIndex],_=Math.max(p.start,d.start),M=Math.min(a.count,Math.min(p.start+p.count,d.start+d.count));for(let y=_,T=M;y<T;y+=3){const A=a.getX(y),C=a.getX(y+1),v=a.getX(y+2);s=Kr(this,m,t,n,c,h,f,A,C,v),s&&(s.faceIndex=Math.floor(y/3),s.face.materialIndex=p.materialIndex,e.push(s))}}else{const g=Math.max(0,d.start),x=Math.min(a.count,d.start+d.count);for(let p=g,m=x;p<m;p+=3){const _=a.getX(p),M=a.getX(p+1),y=a.getX(p+2);s=Kr(this,o,t,n,c,h,f,_,M,y),s&&(s.faceIndex=Math.floor(p/3),e.push(s))}}else if(l!==void 0)if(Array.isArray(o))for(let g=0,x=u.length;g<x;g++){const p=u[g],m=o[p.materialIndex],_=Math.max(p.start,d.start),M=Math.min(l.count,Math.min(p.start+p.count,d.start+d.count));for(let y=_,T=M;y<T;y+=3){const A=y,C=y+1,v=y+2;s=Kr(this,m,t,n,c,h,f,A,C,v),s&&(s.faceIndex=Math.floor(y/3),s.face.materialIndex=p.materialIndex,e.push(s))}}else{const g=Math.max(0,d.start),x=Math.min(l.count,d.start+d.count);for(let p=g,m=x;p<m;p+=3){const _=p,M=p+1,y=p+2;s=Kr(this,o,t,n,c,h,f,_,M,y),s&&(s.faceIndex=Math.floor(p/3),e.push(s))}}}}function _f(i,t,e,n,s,r,o,a){let l;if(t.side===vn?l=n.intersectTriangle(o,r,s,!0,a):l=n.intersectTriangle(s,r,o,t.side===Oi,a),l===null)return null;Zr.copy(a),Zr.applyMatrix4(i.matrixWorld);const c=e.ray.origin.distanceTo(Zr);return c<e.near||c>e.far?null:{distance:c,point:Zr.clone(),object:i}}function Kr(i,t,e,n,s,r,o,a,l,c){i.getVertexPosition(a,Xr),i.getVertexPosition(l,qr),i.getVertexPosition(c,Yr);const h=_f(i,t,e,n,Xr,qr,Yr,Nl);if(h){const f=new O;Wn.getBarycoord(Nl,Xr,qr,Yr,f),s&&(h.uv=Wn.getInterpolatedAttribute(s,a,l,c,f,new Tt)),r&&(h.uv1=Wn.getInterpolatedAttribute(r,a,l,c,f,new Tt)),o&&(h.normal=Wn.getInterpolatedAttribute(o,a,l,c,f,new O),h.normal.dot(n.direction)>0&&h.normal.multiplyScalar(-1));const u={a,b:l,c,normal:new O,materialIndex:0};Wn.getNormal(Xr,qr,Yr,u.normal),h.face=u,h.barycoord=f}return h}class ks extends un{constructor(t=null,e=1,n=1,s,r,o,a,l,c=on,h=on,f,u){super(null,o,a,l,c,h,s,r,f,u),this.isDataTexture=!0,this.image={data:t,width:e,height:n},this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}}class Fl extends wn{constructor(t,e,n,s=1){super(t,e,n),this.isInstancedBufferAttribute=!0,this.meshPerAttribute=s}copy(t){return super.copy(t),this.meshPerAttribute=t.meshPerAttribute,this}toJSON(){const t=super.toJSON();return t.meshPerAttribute=this.meshPerAttribute,t.isInstancedBufferAttribute=!0,t}}const Ms=new Ee,Ol=new Ee,Jr=[],zl=new is,vf=new Ee,Qs=new xe,tr=new ss;class On extends xe{constructor(t,e,n){super(t,e),this.isInstancedMesh=!0,this.instanceMatrix=new Fl(new Float32Array(n*16),16),this.previousInstanceMatrix=null,this.instanceColor=null,this.morphTexture=null,this.count=n,this.boundingBox=null,this.boundingSphere=null;for(let s=0;s<n;s++)this.setMatrixAt(s,vf)}computeBoundingBox(){const t=this.geometry,e=this.count;this.boundingBox===null&&(this.boundingBox=new is),t.boundingBox===null&&t.computeBoundingBox(),this.boundingBox.makeEmpty();for(let n=0;n<e;n++)this.getMatrixAt(n,Ms),zl.copy(t.boundingBox).applyMatrix4(Ms),this.boundingBox.union(zl)}computeBoundingSphere(){const t=this.geometry,e=this.count;this.boundingSphere===null&&(this.boundingSphere=new ss),t.boundingSphere===null&&t.computeBoundingSphere(),this.boundingSphere.makeEmpty();for(let n=0;n<e;n++)this.getMatrixAt(n,Ms),tr.copy(t.boundingSphere).applyMatrix4(Ms),this.boundingSphere.union(tr)}copy(t,e){return super.copy(t,e),this.instanceMatrix.copy(t.instanceMatrix),t.previousInstanceMatrix!==null&&(this.previousInstanceMatrix=t.previousInstanceMatrix.clone()),t.morphTexture!==null&&(this.morphTexture=t.morphTexture.clone()),t.instanceColor!==null&&(this.instanceColor=t.instanceColor.clone()),this.count=t.count,t.boundingBox!==null&&(this.boundingBox=t.boundingBox.clone()),t.boundingSphere!==null&&(this.boundingSphere=t.boundingSphere.clone()),this}getColorAt(t,e){e.fromArray(this.instanceColor.array,t*3)}getMatrixAt(t,e){e.fromArray(this.instanceMatrix.array,t*16)}getMorphAt(t,e){const n=e.morphTargetInfluences,s=this.morphTexture.source.data.data,r=n.length+1,o=t*r+1;for(let a=0;a<n.length;a++)n[a]=s[o+a]}raycast(t,e){const n=this.matrixWorld,s=this.count;if(Qs.geometry=this.geometry,Qs.material=this.material,Qs.material!==void 0&&(this.boundingSphere===null&&this.computeBoundingSphere(),tr.copy(this.boundingSphere),tr.applyMatrix4(n),t.ray.intersectsSphere(tr)!==!1))for(let r=0;r<s;r++){this.getMatrixAt(r,Ms),Ol.multiplyMatrices(n,Ms),Qs.matrixWorld=Ol,Qs.raycast(t,Jr);for(let o=0,a=Jr.length;o<a;o++){const l=Jr[o];l.instanceId=r,l.object=this,e.push(l)}Jr.length=0}}setColorAt(t,e){this.instanceColor===null&&(this.instanceColor=new Fl(new Float32Array(this.instanceMatrix.count*3).fill(1),3)),e.toArray(this.instanceColor.array,t*3)}setMatrixAt(t,e){e.toArray(this.instanceMatrix.array,t*16)}setMorphAt(t,e){const n=e.morphTargetInfluences,s=n.length+1;this.morphTexture===null&&(this.morphTexture=new ks(new Float32Array(s*this.count),s,this.count,ko,Xn));const r=this.morphTexture.source.data.data;let o=0;for(let c=0;c<n.length;c++)o+=n[c];const a=this.geometry.morphTargetsRelative?1:1-o,l=s*t;r[l]=a,r.set(n,l+1)}updateMorphTargets(){}dispose(){this.dispatchEvent({type:"dispose"}),this.morphTexture!==null&&(this.morphTexture.dispose(),this.morphTexture=null)}}const _a=new O,Mf=new O,yf=new de;class Pi{constructor(t=new O(1,0,0),e=0){this.isPlane=!0,this.normal=t,this.constant=e}set(t,e){return this.normal.copy(t),this.constant=e,this}setComponents(t,e,n,s){return this.normal.set(t,e,n),this.constant=s,this}setFromNormalAndCoplanarPoint(t,e){return this.normal.copy(t),this.constant=-e.dot(this.normal),this}setFromCoplanarPoints(t,e,n){const s=_a.subVectors(n,e).cross(Mf.subVectors(t,e)).normalize();return this.setFromNormalAndCoplanarPoint(s,t),this}copy(t){return this.normal.copy(t.normal),this.constant=t.constant,this}normalize(){const t=1/this.normal.length();return this.normal.multiplyScalar(t),this.constant*=t,this}negate(){return this.constant*=-1,this.normal.negate(),this}distanceToPoint(t){return this.normal.dot(t)+this.constant}distanceToSphere(t){return this.distanceToPoint(t.center)-t.radius}projectPoint(t,e){return e.copy(t).addScaledVector(this.normal,-this.distanceToPoint(t))}intersectLine(t,e){const n=t.delta(_a),s=this.normal.dot(n);if(s===0)return this.distanceToPoint(t.start)===0?e.copy(t.start):null;const r=-(t.start.dot(this.normal)+this.constant)/s;return r<0||r>1?null:e.copy(t.start).addScaledVector(n,r)}intersectsLine(t){const e=this.distanceToPoint(t.start),n=this.distanceToPoint(t.end);return e<0&&n>0||n<0&&e>0}intersectsBox(t){return t.intersectsPlane(this)}intersectsSphere(t){return t.intersectsPlane(this)}coplanarPoint(t){return t.copy(this.normal).multiplyScalar(-this.constant)}applyMatrix4(t,e){const n=e||yf.getNormalMatrix(t),s=this.coplanarPoint(_a).applyMatrix4(t),r=this.normal.applyMatrix3(n).normalize();return this.constant=-s.dot(r),this}translate(t){return this.constant-=t.dot(this.normal),this}equals(t){return t.normal.equals(this.normal)&&t.constant===this.constant}clone(){return new this.constructor().copy(this)}}const Hi=new ss,Sf=new Tt(.5,.5),$r=new O;class $0{constructor(t=new Pi,e=new Pi,n=new Pi,s=new Pi,r=new Pi,o=new Pi){this.planes=[t,e,n,s,r,o]}set(t,e,n,s,r,o){const a=this.planes;return a[0].copy(t),a[1].copy(e),a[2].copy(n),a[3].copy(s),a[4].copy(r),a[5].copy(o),this}copy(t){const e=this.planes;for(let n=0;n<6;n++)e[n].copy(t.planes[n]);return this}setFromProjectionMatrix(t,e=$n,n=!1){const s=this.planes,r=t.elements,o=r[0],a=r[1],l=r[2],c=r[3],h=r[4],f=r[5],u=r[6],d=r[7],g=r[8],x=r[9],p=r[10],m=r[11],_=r[12],M=r[13],y=r[14],T=r[15];if(s[0].setComponents(c-o,d-h,m-g,T-_).normalize(),s[1].setComponents(c+o,d+h,m+g,T+_).normalize(),s[2].setComponents(c+a,d+f,m+x,T+M).normalize(),s[3].setComponents(c-a,d-f,m-x,T-M).normalize(),n)s[4].setComponents(l,u,p,y).normalize(),s[5].setComponents(c-l,d-u,m-p,T-y).normalize();else if(s[4].setComponents(c-l,d-u,m-p,T-y).normalize(),e===$n)s[5].setComponents(c+l,d+u,m+p,T+y).normalize();else if(e===wr)s[5].setComponents(l,u,p,y).normalize();else throw new Error("THREE.Frustum.setFromProjectionMatrix(): Invalid coordinate system: "+e);return this}intersectsObject(t){if(t.boundingSphere!==void 0)t.boundingSphere===null&&t.computeBoundingSphere(),Hi.copy(t.boundingSphere).applyMatrix4(t.matrixWorld);else{const e=t.geometry;e.boundingSphere===null&&e.computeBoundingSphere(),Hi.copy(e.boundingSphere).applyMatrix4(t.matrixWorld)}return this.intersectsSphere(Hi)}intersectsSprite(t){Hi.center.set(0,0,0);const e=Sf.distanceTo(t.center);return Hi.radius=.7071067811865476+e,Hi.applyMatrix4(t.matrixWorld),this.intersectsSphere(Hi)}intersectsSphere(t){const e=this.planes,n=t.center,s=-t.radius;for(let r=0;r<6;r++)if(e[r].distanceToPoint(n)<s)return!1;return!0}intersectsBox(t){const e=this.planes;for(let n=0;n<6;n++){const s=e[n];if($r.x=s.normal.x>0?t.max.x:t.min.x,$r.y=s.normal.y>0?t.max.y:t.min.y,$r.z=s.normal.z>0?t.max.z:t.min.z,s.distanceToPoint($r)<0)return!1}return!0}containsPoint(t){const e=this.planes;for(let n=0;n<6;n++)if(e[n].distanceToPoint(t)<0)return!1;return!0}clone(){return new this.constructor().copy(this)}}class Vs extends rs{constructor(t){super(),this.isLineBasicMaterial=!0,this.type="LineBasicMaterial",this.color=new oe(16777215),this.map=null,this.linewidth=1,this.linecap="round",this.linejoin="round",this.fog=!0,this.setValues(t)}copy(t){return super.copy(t),this.color.copy(t.color),this.map=t.map,this.linewidth=t.linewidth,this.linecap=t.linecap,this.linejoin=t.linejoin,this.fog=t.fog,this}}const Ro=new O,Po=new O,Bl=new Ee,er=new Vo,Qr=new ss,va=new O,kl=new O;class gh extends Ne{constructor(t=new _e,e=new Vs){super(),this.isLine=!0,this.type="Line",this.geometry=t,this.material=e,this.morphTargetDictionary=void 0,this.morphTargetInfluences=void 0,this.updateMorphTargets()}copy(t,e){return super.copy(t,e),this.material=Array.isArray(t.material)?t.material.slice():t.material,this.geometry=t.geometry,this}computeLineDistances(){const t=this.geometry;if(t.index===null){const e=t.attributes.position,n=[0];for(let s=1,r=e.count;s<r;s++)Ro.fromBufferAttribute(e,s-1),Po.fromBufferAttribute(e,s),n[s]=n[s-1],n[s]+=Ro.distanceTo(Po);t.setAttribute("lineDistance",new $t(n,1))}else le("Line.computeLineDistances(): Computation only possible with non-indexed BufferGeometry.");return this}raycast(t,e){const n=this.geometry,s=this.matrixWorld,r=t.params.Line.threshold,o=n.drawRange;if(n.boundingSphere===null&&n.computeBoundingSphere(),Qr.copy(n.boundingSphere),Qr.applyMatrix4(s),Qr.radius+=r,t.ray.intersectsSphere(Qr)===!1)return;Bl.copy(s).invert(),er.copy(t.ray).applyMatrix4(Bl);const a=r/((this.scale.x+this.scale.y+this.scale.z)/3),l=a*a,c=this.isLineSegments?2:1,h=n.index,u=n.attributes.position;if(h!==null){const d=Math.max(0,o.start),g=Math.min(h.count,o.start+o.count);for(let x=d,p=g-1;x<p;x+=c){const m=h.getX(x),_=h.getX(x+1),M=to(this,t,er,l,m,_,x);M&&e.push(M)}if(this.isLineLoop){const x=h.getX(g-1),p=h.getX(d),m=to(this,t,er,l,x,p,g-1);m&&e.push(m)}}else{const d=Math.max(0,o.start),g=Math.min(u.count,o.start+o.count);for(let x=d,p=g-1;x<p;x+=c){const m=to(this,t,er,l,x,x+1,x);m&&e.push(m)}if(this.isLineLoop){const x=to(this,t,er,l,g-1,d,g-1);x&&e.push(x)}}}updateMorphTargets(){const e=this.geometry.morphAttributes,n=Object.keys(e);if(n.length>0){const s=e[n[0]];if(s!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let r=0,o=s.length;r<o;r++){const a=s[r].name||String(r);this.morphTargetInfluences.push(0),this.morphTargetDictionary[a]=r}}}}}function to(i,t,e,n,s,r,o){const a=i.geometry.attributes.position;if(Ro.fromBufferAttribute(a,s),Po.fromBufferAttribute(a,r),e.distanceSqToSegment(Ro,Po,va,kl)>n)return;va.applyMatrix4(i.matrixWorld);const c=t.ray.origin.distanceTo(va);if(!(c<t.near||c>t.far))return{distance:c,point:kl.clone().applyMatrix4(i.matrixWorld),index:o,face:null,faceIndex:null,barycoord:null,object:i}}const Vl=new O,Gl=new O;class Do extends gh{constructor(t,e){super(t,e),this.isLineSegments=!0,this.type="LineSegments"}computeLineDistances(){const t=this.geometry;if(t.index===null){const e=t.attributes.position,n=[];for(let s=0,r=e.count;s<r;s+=2)Vl.fromBufferAttribute(e,s),Gl.fromBufferAttribute(e,s+1),n[s]=s===0?0:n[s-1],n[s+1]=n[s]+Vl.distanceTo(Gl);t.setAttribute("lineDistance",new $t(n,1))}else le("LineSegments.computeLineDistances(): Computation only possible with non-indexed BufferGeometry.");return this}}class bf extends gh{constructor(t,e){super(t,e),this.isLineLoop=!0,this.type="LineLoop"}}class Q0 extends rs{constructor(t){super(),this.isPointsMaterial=!0,this.type="PointsMaterial",this.color=new oe(16777215),this.map=null,this.alphaMap=null,this.size=1,this.sizeAttenuation=!0,this.fog=!0,this.setValues(t)}copy(t){return super.copy(t),this.color.copy(t.color),this.map=t.map,this.alphaMap=t.alphaMap,this.size=t.size,this.sizeAttenuation=t.sizeAttenuation,this.fog=t.fog,this}}const Hl=new Ee,A0=new Vo,eo=new ss,no=new O;class xh extends Ne{constructor(t=new _e,e=new Q0){super(),this.isPoints=!0,this.type="Points",this.geometry=t,this.material=e,this.morphTargetDictionary=void 0,this.morphTargetInfluences=void 0,this.updateMorphTargets()}copy(t,e){return super.copy(t,e),this.material=Array.isArray(t.material)?t.material.slice():t.material,this.geometry=t.geometry,this}raycast(t,e){const n=this.geometry,s=this.matrixWorld,r=t.params.Points.threshold,o=n.drawRange;if(n.boundingSphere===null&&n.computeBoundingSphere(),eo.copy(n.boundingSphere),eo.applyMatrix4(s),eo.radius+=r,t.ray.intersectsSphere(eo)===!1)return;Hl.copy(s).invert(),A0.copy(t.ray).applyMatrix4(Hl);const a=r/((this.scale.x+this.scale.y+this.scale.z)/3),l=a*a,c=n.index,f=n.attributes.position;if(c!==null){const u=Math.max(0,o.start),d=Math.min(c.count,o.start+o.count);for(let g=u,x=d;g<x;g++){const p=c.getX(g);no.fromBufferAttribute(f,p),Wl(no,p,l,s,t,e,this)}}else{const u=Math.max(0,o.start),d=Math.min(f.count,o.start+o.count);for(let g=u,x=d;g<x;g++)no.fromBufferAttribute(f,g),Wl(no,g,l,s,t,e,this)}}updateMorphTargets(){const e=this.geometry.morphAttributes,n=Object.keys(e);if(n.length>0){const s=e[n[0]];if(s!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let r=0,o=s.length;r<o;r++){const a=s[r].name||String(r);this.morphTargetInfluences.push(0),this.morphTargetDictionary[a]=r}}}}}function Wl(i,t,e,n,s,r,o){const a=A0.distanceSqToPoint(i);if(a<e){const l=new O;A0.closestPointToPoint(i,l),l.applyMatrix4(n);const c=s.ray.origin.distanceTo(l);if(c<s.near||c>s.far)return;r.push({distance:c,distanceToRay:Math.sqrt(a),point:l,index:t,face:null,faceIndex:null,barycoord:null,object:o})}}class _h extends un{constructor(t=[],e=Qi,n,s,r,o,a,l,c,h){super(t,e,n,s,r,o,a,l,c,h),this.isCubeTexture=!0,this.flipY=!1}get images(){return this.image}set images(t){this.image=t}}class Mo extends un{constructor(t,e,n,s,r,o,a,l,c){super(t,e,n,s,r,o,a,l,c),this.isCanvasTexture=!0,this.needsUpdate=!0}}class Tr extends un{constructor(t,e,n=ei,s,r,o,a=on,l=on,c,h=Mi,f=1){if(h!==Mi&&h!==Ki)throw new Error("DepthTexture format must be either THREE.DepthFormat or THREE.DepthStencilFormat");const u={width:t,height:e,depth:f};super(u,s,r,o,a,l,h,n,c),this.isDepthTexture=!0,this.flipY=!1,this.generateMipmaps=!1,this.compareFunction=null}copy(t){return super.copy(t),this.source=new K0(Object.assign({},t.image)),this.compareFunction=t.compareFunction,this}toJSON(t){const e=super.toJSON(t);return this.compareFunction!==null&&(e.compareFunction=this.compareFunction),e}}class wf extends Tr{constructor(t,e=ei,n=Qi,s,r,o=on,a=on,l,c=Mi){const h={width:t,height:t,depth:1},f=[h,h,h,h,h,h];super(t,t,e,n,s,r,o,a,l,c),this.image=f,this.isCubeDepthTexture=!0,this.isCubeTexture=!0}get images(){return this.image}set images(t){this.image=t}}class vh extends un{constructor(t=null){super(),this.sourceTexture=t,this.isExternalTexture=!0}copy(t){return super.copy(t),this.sourceTexture=t.sourceTexture,this}}class nn extends _e{constructor(t=1,e=1,n=1,s=1,r=1,o=1){super(),this.type="BoxGeometry",this.parameters={width:t,height:e,depth:n,widthSegments:s,heightSegments:r,depthSegments:o};const a=this;s=Math.floor(s),r=Math.floor(r),o=Math.floor(o);const l=[],c=[],h=[],f=[];let u=0,d=0;g("z","y","x",-1,-1,n,e,t,o,r,0),g("z","y","x",1,-1,n,e,-t,o,r,1),g("x","z","y",1,1,t,n,e,s,o,2),g("x","z","y",1,-1,t,n,-e,s,o,3),g("x","y","z",1,-1,t,e,n,s,r,4),g("x","y","z",-1,-1,t,e,-n,s,r,5),this.setIndex(l),this.setAttribute("position",new $t(c,3)),this.setAttribute("normal",new $t(h,3)),this.setAttribute("uv",new $t(f,2));function g(x,p,m,_,M,y,T,A,C,v,b){const F=y/C,P=T/v,D=y/2,k=T/2,V=A/2,N=C+1,I=v+1;let U=0,W=0;const K=new O;for(let j=0;j<I;j++){const ut=j*P-k;for(let xt=0;xt<N;xt++){const Ct=xt*F-D;K[x]=Ct*_,K[p]=ut*M,K[m]=V,c.push(K.x,K.y,K.z),K[x]=0,K[p]=0,K[m]=A>0?1:-1,h.push(K.x,K.y,K.z),f.push(xt/C),f.push(1-j/v),U+=1}}for(let j=0;j<v;j++)for(let ut=0;ut<C;ut++){const xt=u+ut+N*j,Ct=u+ut+N*(j+1),Lt=u+(ut+1)+N*(j+1),Yt=u+(ut+1)+N*j;l.push(xt,Ct,Yt),l.push(Ct,Lt,Yt),W+=6}a.addGroup(d,W,b),d+=W,u+=U}}copy(t){return super.copy(t),this.parameters=Object.assign({},t.parameters),this}static fromJSON(t){return new nn(t.width,t.height,t.depth,t.widthSegments,t.heightSegments,t.depthSegments)}}class Go extends _e{constructor(t=1,e=1,n=4,s=8,r=1){super(),this.type="CapsuleGeometry",this.parameters={radius:t,height:e,capSegments:n,radialSegments:s,heightSegments:r},e=Math.max(0,e),n=Math.max(1,Math.floor(n)),s=Math.max(3,Math.floor(s)),r=Math.max(1,Math.floor(r));const o=[],a=[],l=[],c=[],h=e/2,f=Math.PI/2*t,u=e,d=2*f+u,g=n*2+r,x=s+1,p=new O,m=new O;for(let _=0;_<=g;_++){let M=0,y=0,T=0,A=0;if(_<=n){const b=_/n,F=b*Math.PI/2;y=-h-t*Math.cos(F),T=t*Math.sin(F),A=-t*Math.cos(F),M=b*f}else if(_<=n+r){const b=(_-n)/r;y=-h+b*e,T=t,A=0,M=f+b*u}else{const b=(_-n-r)/n,F=b*Math.PI/2;y=h+t*Math.sin(F),T=t*Math.cos(F),A=t*Math.sin(F),M=f+u+b*f}const C=Math.max(0,Math.min(1,M/d));let v=0;_===0?v=.5/s:_===g&&(v=-.5/s);for(let b=0;b<=s;b++){const F=b/s,P=F*Math.PI*2,D=Math.sin(P),k=Math.cos(P);m.x=-T*k,m.y=y,m.z=T*D,a.push(m.x,m.y,m.z),p.set(-T*k,A,T*D),p.normalize(),l.push(p.x,p.y,p.z),c.push(F+v,C)}if(_>0){const b=(_-1)*x;for(let F=0;F<s;F++){const P=b+F,D=b+F+1,k=_*x+F,V=_*x+F+1;o.push(P,D,k),o.push(D,V,k)}}}this.setIndex(o),this.setAttribute("position",new $t(a,3)),this.setAttribute("normal",new $t(l,3)),this.setAttribute("uv",new $t(c,2))}copy(t){return super.copy(t),this.parameters=Object.assign({},t.parameters),this}static fromJSON(t){return new Go(t.radius,t.height,t.capSegments,t.radialSegments,t.heightSegments)}}class Lo extends _e{constructor(t=1,e=32,n=0,s=Math.PI*2){super(),this.type="CircleGeometry",this.parameters={radius:t,segments:e,thetaStart:n,thetaLength:s},e=Math.max(3,e);const r=[],o=[],a=[],l=[],c=new O,h=new Tt;o.push(0,0,0),a.push(0,0,1),l.push(.5,.5);for(let f=0,u=3;f<=e;f++,u+=3){const d=n+f/e*s;c.x=t*Math.cos(d),c.y=t*Math.sin(d),o.push(c.x,c.y,c.z),a.push(0,0,1),h.x=(o[u]/t+1)/2,h.y=(o[u+1]/t+1)/2,l.push(h.x,h.y)}for(let f=1;f<=e;f++)r.push(f,f+1,0);this.setIndex(r),this.setAttribute("position",new $t(o,3)),this.setAttribute("normal",new $t(a,3)),this.setAttribute("uv",new $t(l,2))}copy(t){return super.copy(t),this.parameters=Object.assign({},t.parameters),this}static fromJSON(t){return new Lo(t.radius,t.segments,t.thetaStart,t.thetaLength)}}class en extends _e{constructor(t=1,e=1,n=1,s=32,r=1,o=!1,a=0,l=Math.PI*2){super(),this.type="CylinderGeometry",this.parameters={radiusTop:t,radiusBottom:e,height:n,radialSegments:s,heightSegments:r,openEnded:o,thetaStart:a,thetaLength:l};const c=this;s=Math.floor(s),r=Math.floor(r);const h=[],f=[],u=[],d=[];let g=0;const x=[],p=n/2;let m=0;_(),o===!1&&(t>0&&M(!0),e>0&&M(!1)),this.setIndex(h),this.setAttribute("position",new $t(f,3)),this.setAttribute("normal",new $t(u,3)),this.setAttribute("uv",new $t(d,2));function _(){const y=new O,T=new O;let A=0;const C=(e-t)/n;for(let v=0;v<=r;v++){const b=[],F=v/r,P=F*(e-t)+t;for(let D=0;D<=s;D++){const k=D/s,V=k*l+a,N=Math.sin(V),I=Math.cos(V);T.x=P*N,T.y=-F*n+p,T.z=P*I,f.push(T.x,T.y,T.z),y.set(N,C,I).normalize(),u.push(y.x,y.y,y.z),d.push(k,1-F),b.push(g++)}x.push(b)}for(let v=0;v<s;v++)for(let b=0;b<r;b++){const F=x[b][v],P=x[b+1][v],D=x[b+1][v+1],k=x[b][v+1];(t>0||b!==0)&&(h.push(F,P,k),A+=3),(e>0||b!==r-1)&&(h.push(P,D,k),A+=3)}c.addGroup(m,A,0),m+=A}function M(y){const T=g,A=new Tt,C=new O;let v=0;const b=y===!0?t:e,F=y===!0?1:-1;for(let D=1;D<=s;D++)f.push(0,p*F,0),u.push(0,F,0),d.push(.5,.5),g++;const P=g;for(let D=0;D<=s;D++){const V=D/s*l+a,N=Math.cos(V),I=Math.sin(V);C.x=b*I,C.y=p*F,C.z=b*N,f.push(C.x,C.y,C.z),u.push(0,F,0),A.x=N*.5+.5,A.y=I*.5*F+.5,d.push(A.x,A.y),g++}for(let D=0;D<s;D++){const k=T+D,V=P+D;y===!0?h.push(V,V+1,k):h.push(V+1,V,k),v+=3}c.addGroup(m,v,y===!0?1:2),m+=v}}copy(t){return super.copy(t),this.parameters=Object.assign({},t.parameters),this}static fromJSON(t){return new en(t.radiusTop,t.radiusBottom,t.height,t.radialSegments,t.heightSegments,t.openEnded,t.thetaStart,t.thetaLength)}}class tl extends _e{constructor(t=[],e=[],n=1,s=0){super(),this.type="PolyhedronGeometry",this.parameters={vertices:t,indices:e,radius:n,detail:s};const r=[],o=[];a(s),c(n),h(),this.setAttribute("position",new $t(r,3)),this.setAttribute("normal",new $t(r.slice(),3)),this.setAttribute("uv",new $t(o,2)),s===0?this.computeVertexNormals():this.normalizeNormals();function a(_){const M=new O,y=new O,T=new O;for(let A=0;A<e.length;A+=3)d(e[A+0],M),d(e[A+1],y),d(e[A+2],T),l(M,y,T,_)}function l(_,M,y,T){const A=T+1,C=[];for(let v=0;v<=A;v++){C[v]=[];const b=_.clone().lerp(y,v/A),F=M.clone().lerp(y,v/A),P=A-v;for(let D=0;D<=P;D++)D===0&&v===A?C[v][D]=b:C[v][D]=b.clone().lerp(F,D/P)}for(let v=0;v<A;v++)for(let b=0;b<2*(A-v)-1;b++){const F=Math.floor(b/2);b%2===0?(u(C[v][F+1]),u(C[v+1][F]),u(C[v][F])):(u(C[v][F+1]),u(C[v+1][F+1]),u(C[v+1][F]))}}function c(_){const M=new O;for(let y=0;y<r.length;y+=3)M.x=r[y+0],M.y=r[y+1],M.z=r[y+2],M.normalize().multiplyScalar(_),r[y+0]=M.x,r[y+1]=M.y,r[y+2]=M.z}function h(){const _=new O;for(let M=0;M<r.length;M+=3){_.x=r[M+0],_.y=r[M+1],_.z=r[M+2];const y=p(_)/2/Math.PI+.5,T=m(_)/Math.PI+.5;o.push(y,1-T)}g(),f()}function f(){for(let _=0;_<o.length;_+=6){const M=o[_+0],y=o[_+2],T=o[_+4],A=Math.max(M,y,T),C=Math.min(M,y,T);A>.9&&C<.1&&(M<.2&&(o[_+0]+=1),y<.2&&(o[_+2]+=1),T<.2&&(o[_+4]+=1))}}function u(_){r.push(_.x,_.y,_.z)}function d(_,M){const y=_*3;M.x=t[y+0],M.y=t[y+1],M.z=t[y+2]}function g(){const _=new O,M=new O,y=new O,T=new O,A=new Tt,C=new Tt,v=new Tt;for(let b=0,F=0;b<r.length;b+=9,F+=6){_.set(r[b+0],r[b+1],r[b+2]),M.set(r[b+3],r[b+4],r[b+5]),y.set(r[b+6],r[b+7],r[b+8]),A.set(o[F+0],o[F+1]),C.set(o[F+2],o[F+3]),v.set(o[F+4],o[F+5]),T.copy(_).add(M).add(y).divideScalar(3);const P=p(T);x(A,F+0,_,P),x(C,F+2,M,P),x(v,F+4,y,P)}}function x(_,M,y,T){T<0&&_.x===1&&(o[M]=_.x-1),y.x===0&&y.z===0&&(o[M]=T/2/Math.PI+.5)}function p(_){return Math.atan2(_.z,-_.x)}function m(_){return Math.atan2(-_.y,Math.sqrt(_.x*_.x+_.z*_.z))}}copy(t){return super.copy(t),this.parameters=Object.assign({},t.parameters),this}static fromJSON(t){return new tl(t.vertices,t.indices,t.radius,t.detail)}}class si{constructor(){this.type="Curve",this.arcLengthDivisions=200,this.needsUpdate=!1,this.cacheArcLengths=null}getPoint(){le("Curve: .getPoint() not implemented.")}getPointAt(t,e){const n=this.getUtoTmapping(t);return this.getPoint(n,e)}getPoints(t=5){const e=[];for(let n=0;n<=t;n++)e.push(this.getPoint(n/t));return e}getSpacedPoints(t=5){const e=[];for(let n=0;n<=t;n++)e.push(this.getPointAt(n/t));return e}getLength(){const t=this.getLengths();return t[t.length-1]}getLengths(t=this.arcLengthDivisions){if(this.cacheArcLengths&&this.cacheArcLengths.length===t+1&&!this.needsUpdate)return this.cacheArcLengths;this.needsUpdate=!1;const e=[];let n,s=this.getPoint(0),r=0;e.push(0);for(let o=1;o<=t;o++)n=this.getPoint(o/t),r+=n.distanceTo(s),e.push(r),s=n;return this.cacheArcLengths=e,e}updateArcLengths(){this.needsUpdate=!0,this.getLengths()}getUtoTmapping(t,e=null){const n=this.getLengths();let s=0;const r=n.length;let o;e?o=e:o=t*n[r-1];let a=0,l=r-1,c;for(;a<=l;)if(s=Math.floor(a+(l-a)/2),c=n[s]-o,c<0)a=s+1;else if(c>0)l=s-1;else{l=s;break}if(s=l,n[s]===o)return s/(r-1);const h=n[s],u=n[s+1]-h,d=(o-h)/u;return(s+d)/(r-1)}getTangent(t,e){let s=t-1e-4,r=t+1e-4;s<0&&(s=0),r>1&&(r=1);const o=this.getPoint(s),a=this.getPoint(r),l=e||(o.isVector2?new Tt:new O);return l.copy(a).sub(o).normalize(),l}getTangentAt(t,e){const n=this.getUtoTmapping(t);return this.getTangent(n,e)}computeFrenetFrames(t,e=!1){const n=new O,s=[],r=[],o=[],a=new O,l=new Ee;for(let d=0;d<=t;d++){const g=d/t;s[d]=this.getTangentAt(g,new O)}r[0]=new O,o[0]=new O;let c=Number.MAX_VALUE;const h=Math.abs(s[0].x),f=Math.abs(s[0].y),u=Math.abs(s[0].z);h<=c&&(c=h,n.set(1,0,0)),f<=c&&(c=f,n.set(0,1,0)),u<=c&&n.set(0,0,1),a.crossVectors(s[0],n).normalize(),r[0].crossVectors(s[0],a),o[0].crossVectors(s[0],r[0]);for(let d=1;d<=t;d++){if(r[d]=r[d-1].clone(),o[d]=o[d-1].clone(),a.crossVectors(s[d-1],s[d]),a.length()>Number.EPSILON){a.normalize();const g=Math.acos(me(s[d-1].dot(s[d]),-1,1));r[d].applyMatrix4(l.makeRotationAxis(a,g))}o[d].crossVectors(s[d],r[d])}if(e===!0){let d=Math.acos(me(r[0].dot(r[t]),-1,1));d/=t,s[0].dot(a.crossVectors(r[0],r[t]))>0&&(d=-d);for(let g=1;g<=t;g++)r[g].applyMatrix4(l.makeRotationAxis(s[g],d*g)),o[g].crossVectors(s[g],r[g])}return{tangents:s,normals:r,binormals:o}}clone(){return new this.constructor().copy(this)}copy(t){return this.arcLengthDivisions=t.arcLengthDivisions,this}toJSON(){const t={metadata:{version:4.7,type:"Curve",generator:"Curve.toJSON"}};return t.arcLengthDivisions=this.arcLengthDivisions,t.type=this.type,t}fromJSON(t){return this.arcLengthDivisions=t.arcLengthDivisions,this}}class el extends si{constructor(t=0,e=0,n=1,s=1,r=0,o=Math.PI*2,a=!1,l=0){super(),this.isEllipseCurve=!0,this.type="EllipseCurve",this.aX=t,this.aY=e,this.xRadius=n,this.yRadius=s,this.aStartAngle=r,this.aEndAngle=o,this.aClockwise=a,this.aRotation=l}getPoint(t,e=new Tt){const n=e,s=Math.PI*2;let r=this.aEndAngle-this.aStartAngle;const o=Math.abs(r)<Number.EPSILON;for(;r<0;)r+=s;for(;r>s;)r-=s;r<Number.EPSILON&&(o?r=0:r=s),this.aClockwise===!0&&!o&&(r===s?r=-s:r=r-s);const a=this.aStartAngle+t*r;let l=this.aX+this.xRadius*Math.cos(a),c=this.aY+this.yRadius*Math.sin(a);if(this.aRotation!==0){const h=Math.cos(this.aRotation),f=Math.sin(this.aRotation),u=l-this.aX,d=c-this.aY;l=u*h-d*f+this.aX,c=u*f+d*h+this.aY}return n.set(l,c)}copy(t){return super.copy(t),this.aX=t.aX,this.aY=t.aY,this.xRadius=t.xRadius,this.yRadius=t.yRadius,this.aStartAngle=t.aStartAngle,this.aEndAngle=t.aEndAngle,this.aClockwise=t.aClockwise,this.aRotation=t.aRotation,this}toJSON(){const t=super.toJSON();return t.aX=this.aX,t.aY=this.aY,t.xRadius=this.xRadius,t.yRadius=this.yRadius,t.aStartAngle=this.aStartAngle,t.aEndAngle=this.aEndAngle,t.aClockwise=this.aClockwise,t.aRotation=this.aRotation,t}fromJSON(t){return super.fromJSON(t),this.aX=t.aX,this.aY=t.aY,this.xRadius=t.xRadius,this.yRadius=t.yRadius,this.aStartAngle=t.aStartAngle,this.aEndAngle=t.aEndAngle,this.aClockwise=t.aClockwise,this.aRotation=t.aRotation,this}}class Ef extends el{constructor(t,e,n,s,r,o){super(t,e,n,n,s,r,o),this.isArcCurve=!0,this.type="ArcCurve"}}function nl(){let i=0,t=0,e=0,n=0;function s(r,o,a,l){i=r,t=a,e=-3*r+3*o-2*a-l,n=2*r-2*o+a+l}return{initCatmullRom:function(r,o,a,l,c){s(o,a,c*(a-r),c*(l-o))},initNonuniformCatmullRom:function(r,o,a,l,c,h,f){let u=(o-r)/c-(a-r)/(c+h)+(a-o)/h,d=(a-o)/h-(l-o)/(h+f)+(l-a)/f;u*=h,d*=h,s(o,a,u,d)},calc:function(r){const o=r*r,a=o*r;return i+t*r+e*o+n*a}}}const io=new O,Ma=new nl,ya=new nl,Sa=new nl;class Mh extends si{constructor(t=[],e=!1,n="centripetal",s=.5){super(),this.isCatmullRomCurve3=!0,this.type="CatmullRomCurve3",this.points=t,this.closed=e,this.curveType=n,this.tension=s}getPoint(t,e=new O){const n=e,s=this.points,r=s.length,o=(r-(this.closed?0:1))*t;let a=Math.floor(o),l=o-a;this.closed?a+=a>0?0:(Math.floor(Math.abs(a)/r)+1)*r:l===0&&a===r-1&&(a=r-2,l=1);let c,h;this.closed||a>0?c=s[(a-1)%r]:(io.subVectors(s[0],s[1]).add(s[0]),c=io);const f=s[a%r],u=s[(a+1)%r];if(this.closed||a+2<r?h=s[(a+2)%r]:(io.subVectors(s[r-1],s[r-2]).add(s[r-1]),h=io),this.curveType==="centripetal"||this.curveType==="chordal"){const d=this.curveType==="chordal"?.5:.25;let g=Math.pow(c.distanceToSquared(f),d),x=Math.pow(f.distanceToSquared(u),d),p=Math.pow(u.distanceToSquared(h),d);x<1e-4&&(x=1),g<1e-4&&(g=x),p<1e-4&&(p=x),Ma.initNonuniformCatmullRom(c.x,f.x,u.x,h.x,g,x,p),ya.initNonuniformCatmullRom(c.y,f.y,u.y,h.y,g,x,p),Sa.initNonuniformCatmullRom(c.z,f.z,u.z,h.z,g,x,p)}else this.curveType==="catmullrom"&&(Ma.initCatmullRom(c.x,f.x,u.x,h.x,this.tension),ya.initCatmullRom(c.y,f.y,u.y,h.y,this.tension),Sa.initCatmullRom(c.z,f.z,u.z,h.z,this.tension));return n.set(Ma.calc(l),ya.calc(l),Sa.calc(l)),n}copy(t){super.copy(t),this.points=[];for(let e=0,n=t.points.length;e<n;e++){const s=t.points[e];this.points.push(s.clone())}return this.closed=t.closed,this.curveType=t.curveType,this.tension=t.tension,this}toJSON(){const t=super.toJSON();t.points=[];for(let e=0,n=this.points.length;e<n;e++){const s=this.points[e];t.points.push(s.toArray())}return t.closed=this.closed,t.curveType=this.curveType,t.tension=this.tension,t}fromJSON(t){super.fromJSON(t),this.points=[];for(let e=0,n=t.points.length;e<n;e++){const s=t.points[e];this.points.push(new O().fromArray(s))}return this.closed=t.closed,this.curveType=t.curveType,this.tension=t.tension,this}}function Xl(i,t,e,n,s){const r=(n-t)*.5,o=(s-e)*.5,a=i*i,l=i*a;return(2*e-2*n+r+o)*l+(-3*e+3*n-2*r-o)*a+r*i+e}function Tf(i,t){const e=1-i;return e*e*t}function Af(i,t){return 2*(1-i)*i*t}function Cf(i,t){return i*i*t}function xr(i,t,e,n){return Tf(i,t)+Af(i,e)+Cf(i,n)}function Rf(i,t){const e=1-i;return e*e*e*t}function Pf(i,t){const e=1-i;return 3*e*e*i*t}function Df(i,t){return 3*(1-i)*i*i*t}function Lf(i,t){return i*i*i*t}function _r(i,t,e,n,s){return Rf(i,t)+Pf(i,e)+Df(i,n)+Lf(i,s)}class yh extends si{constructor(t=new Tt,e=new Tt,n=new Tt,s=new Tt){super(),this.isCubicBezierCurve=!0,this.type="CubicBezierCurve",this.v0=t,this.v1=e,this.v2=n,this.v3=s}getPoint(t,e=new Tt){const n=e,s=this.v0,r=this.v1,o=this.v2,a=this.v3;return n.set(_r(t,s.x,r.x,o.x,a.x),_r(t,s.y,r.y,o.y,a.y)),n}copy(t){return super.copy(t),this.v0.copy(t.v0),this.v1.copy(t.v1),this.v2.copy(t.v2),this.v3.copy(t.v3),this}toJSON(){const t=super.toJSON();return t.v0=this.v0.toArray(),t.v1=this.v1.toArray(),t.v2=this.v2.toArray(),t.v3=this.v3.toArray(),t}fromJSON(t){return super.fromJSON(t),this.v0.fromArray(t.v0),this.v1.fromArray(t.v1),this.v2.fromArray(t.v2),this.v3.fromArray(t.v3),this}}class If extends si{constructor(t=new O,e=new O,n=new O,s=new O){super(),this.isCubicBezierCurve3=!0,this.type="CubicBezierCurve3",this.v0=t,this.v1=e,this.v2=n,this.v3=s}getPoint(t,e=new O){const n=e,s=this.v0,r=this.v1,o=this.v2,a=this.v3;return n.set(_r(t,s.x,r.x,o.x,a.x),_r(t,s.y,r.y,o.y,a.y),_r(t,s.z,r.z,o.z,a.z)),n}copy(t){return super.copy(t),this.v0.copy(t.v0),this.v1.copy(t.v1),this.v2.copy(t.v2),this.v3.copy(t.v3),this}toJSON(){const t=super.toJSON();return t.v0=this.v0.toArray(),t.v1=this.v1.toArray(),t.v2=this.v2.toArray(),t.v3=this.v3.toArray(),t}fromJSON(t){return super.fromJSON(t),this.v0.fromArray(t.v0),this.v1.fromArray(t.v1),this.v2.fromArray(t.v2),this.v3.fromArray(t.v3),this}}class Sh extends si{constructor(t=new Tt,e=new Tt){super(),this.isLineCurve=!0,this.type="LineCurve",this.v1=t,this.v2=e}getPoint(t,e=new Tt){const n=e;return t===1?n.copy(this.v2):(n.copy(this.v2).sub(this.v1),n.multiplyScalar(t).add(this.v1)),n}getPointAt(t,e){return this.getPoint(t,e)}getTangent(t,e=new Tt){return e.subVectors(this.v2,this.v1).normalize()}getTangentAt(t,e){return this.getTangent(t,e)}copy(t){return super.copy(t),this.v1.copy(t.v1),this.v2.copy(t.v2),this}toJSON(){const t=super.toJSON();return t.v1=this.v1.toArray(),t.v2=this.v2.toArray(),t}fromJSON(t){return super.fromJSON(t),this.v1.fromArray(t.v1),this.v2.fromArray(t.v2),this}}class C0 extends si{constructor(t=new O,e=new O){super(),this.isLineCurve3=!0,this.type="LineCurve3",this.v1=t,this.v2=e}getPoint(t,e=new O){const n=e;return t===1?n.copy(this.v2):(n.copy(this.v2).sub(this.v1),n.multiplyScalar(t).add(this.v1)),n}getPointAt(t,e){return this.getPoint(t,e)}getTangent(t,e=new O){return e.subVectors(this.v2,this.v1).normalize()}getTangentAt(t,e){return this.getTangent(t,e)}copy(t){return super.copy(t),this.v1.copy(t.v1),this.v2.copy(t.v2),this}toJSON(){const t=super.toJSON();return t.v1=this.v1.toArray(),t.v2=this.v2.toArray(),t}fromJSON(t){return super.fromJSON(t),this.v1.fromArray(t.v1),this.v2.fromArray(t.v2),this}}class bh extends si{constructor(t=new Tt,e=new Tt,n=new Tt){super(),this.isQuadraticBezierCurve=!0,this.type="QuadraticBezierCurve",this.v0=t,this.v1=e,this.v2=n}getPoint(t,e=new Tt){const n=e,s=this.v0,r=this.v1,o=this.v2;return n.set(xr(t,s.x,r.x,o.x),xr(t,s.y,r.y,o.y)),n}copy(t){return super.copy(t),this.v0.copy(t.v0),this.v1.copy(t.v1),this.v2.copy(t.v2),this}toJSON(){const t=super.toJSON();return t.v0=this.v0.toArray(),t.v1=this.v1.toArray(),t.v2=this.v2.toArray(),t}fromJSON(t){return super.fromJSON(t),this.v0.fromArray(t.v0),this.v1.fromArray(t.v1),this.v2.fromArray(t.v2),this}}class wh extends si{constructor(t=new O,e=new O,n=new O){super(),this.isQuadraticBezierCurve3=!0,this.type="QuadraticBezierCurve3",this.v0=t,this.v1=e,this.v2=n}getPoint(t,e=new O){const n=e,s=this.v0,r=this.v1,o=this.v2;return n.set(xr(t,s.x,r.x,o.x),xr(t,s.y,r.y,o.y),xr(t,s.z,r.z,o.z)),n}copy(t){return super.copy(t),this.v0.copy(t.v0),this.v1.copy(t.v1),this.v2.copy(t.v2),this}toJSON(){const t=super.toJSON();return t.v0=this.v0.toArray(),t.v1=this.v1.toArray(),t.v2=this.v2.toArray(),t}fromJSON(t){return super.fromJSON(t),this.v0.fromArray(t.v0),this.v1.fromArray(t.v1),this.v2.fromArray(t.v2),this}}class Eh extends si{constructor(t=[]){super(),this.isSplineCurve=!0,this.type="SplineCurve",this.points=t}getPoint(t,e=new Tt){const n=e,s=this.points,r=(s.length-1)*t,o=Math.floor(r),a=r-o,l=s[o===0?o:o-1],c=s[o],h=s[o>s.length-2?s.length-1:o+1],f=s[o>s.length-3?s.length-1:o+2];return n.set(Xl(a,l.x,c.x,h.x,f.x),Xl(a,l.y,c.y,h.y,f.y)),n}copy(t){super.copy(t),this.points=[];for(let e=0,n=t.points.length;e<n;e++){const s=t.points[e];this.points.push(s.clone())}return this}toJSON(){const t=super.toJSON();t.points=[];for(let e=0,n=this.points.length;e<n;e++){const s=this.points[e];t.points.push(s.toArray())}return t}fromJSON(t){super.fromJSON(t),this.points=[];for(let e=0,n=t.points.length;e<n;e++){const s=t.points[e];this.points.push(new Tt().fromArray(s))}return this}}var Io=Object.freeze({__proto__:null,ArcCurve:Ef,CatmullRomCurve3:Mh,CubicBezierCurve:yh,CubicBezierCurve3:If,EllipseCurve:el,LineCurve:Sh,LineCurve3:C0,QuadraticBezierCurve:bh,QuadraticBezierCurve3:wh,SplineCurve:Eh});class Uf extends si{constructor(){super(),this.type="CurvePath",this.curves=[],this.autoClose=!1}add(t){this.curves.push(t)}closePath(){const t=this.curves[0].getPoint(0),e=this.curves[this.curves.length-1].getPoint(1);if(!t.equals(e)){const n=t.isVector2===!0?"LineCurve":"LineCurve3";this.curves.push(new Io[n](e,t))}return this}getPoint(t,e){const n=t*this.getLength(),s=this.getCurveLengths();let r=0;for(;r<s.length;){if(s[r]>=n){const o=s[r]-n,a=this.curves[r],l=a.getLength(),c=l===0?0:1-o/l;return a.getPointAt(c,e)}r++}return null}getLength(){const t=this.getCurveLengths();return t[t.length-1]}updateArcLengths(){this.needsUpdate=!0,this.cacheLengths=null,this.getCurveLengths()}getCurveLengths(){if(this.cacheLengths&&this.cacheLengths.length===this.curves.length)return this.cacheLengths;const t=[];let e=0;for(let n=0,s=this.curves.length;n<s;n++)e+=this.curves[n].getLength(),t.push(e);return this.cacheLengths=t,t}getSpacedPoints(t=40){const e=[];for(let n=0;n<=t;n++)e.push(this.getPoint(n/t));return this.autoClose&&e.push(e[0]),e}getPoints(t=12){const e=[];let n;for(let s=0,r=this.curves;s<r.length;s++){const o=r[s],a=o.isEllipseCurve?t*2:o.isLineCurve||o.isLineCurve3?1:o.isSplineCurve?t*o.points.length:t,l=o.getPoints(a);for(let c=0;c<l.length;c++){const h=l[c];n&&n.equals(h)||(e.push(h),n=h)}}return this.autoClose&&e.length>1&&!e[e.length-1].equals(e[0])&&e.push(e[0]),e}copy(t){super.copy(t),this.curves=[];for(let e=0,n=t.curves.length;e<n;e++){const s=t.curves[e];this.curves.push(s.clone())}return this.autoClose=t.autoClose,this}toJSON(){const t=super.toJSON();t.autoClose=this.autoClose,t.curves=[];for(let e=0,n=this.curves.length;e<n;e++){const s=this.curves[e];t.curves.push(s.toJSON())}return t}fromJSON(t){super.fromJSON(t),this.autoClose=t.autoClose,this.curves=[];for(let e=0,n=t.curves.length;e<n;e++){const s=t.curves[e];this.curves.push(new Io[s.type]().fromJSON(s))}return this}}class ql extends Uf{constructor(t){super(),this.type="Path",this.currentPoint=new Tt,t&&this.setFromPoints(t)}setFromPoints(t){this.moveTo(t[0].x,t[0].y);for(let e=1,n=t.length;e<n;e++)this.lineTo(t[e].x,t[e].y);return this}moveTo(t,e){return this.currentPoint.set(t,e),this}lineTo(t,e){const n=new Sh(this.currentPoint.clone(),new Tt(t,e));return this.curves.push(n),this.currentPoint.set(t,e),this}quadraticCurveTo(t,e,n,s){const r=new bh(this.currentPoint.clone(),new Tt(t,e),new Tt(n,s));return this.curves.push(r),this.currentPoint.set(n,s),this}bezierCurveTo(t,e,n,s,r,o){const a=new yh(this.currentPoint.clone(),new Tt(t,e),new Tt(n,s),new Tt(r,o));return this.curves.push(a),this.currentPoint.set(r,o),this}splineThru(t){const e=[this.currentPoint.clone()].concat(t),n=new Eh(e);return this.curves.push(n),this.currentPoint.copy(t[t.length-1]),this}arc(t,e,n,s,r,o){const a=this.currentPoint.x,l=this.currentPoint.y;return this.absarc(t+a,e+l,n,s,r,o),this}absarc(t,e,n,s,r,o){return this.absellipse(t,e,n,n,s,r,o),this}ellipse(t,e,n,s,r,o,a,l){const c=this.currentPoint.x,h=this.currentPoint.y;return this.absellipse(t+c,e+h,n,s,r,o,a,l),this}absellipse(t,e,n,s,r,o,a,l){const c=new el(t,e,n,s,r,o,a,l);if(this.curves.length>0){const f=c.getPoint(0);f.equals(this.currentPoint)||this.lineTo(f.x,f.y)}this.curves.push(c);const h=c.getPoint(1);return this.currentPoint.copy(h),this}copy(t){return super.copy(t),this.currentPoint.copy(t.currentPoint),this}toJSON(){const t=super.toJSON();return t.currentPoint=this.currentPoint.toArray(),t}fromJSON(t){return super.fromJSON(t),this.currentPoint.fromArray(t.currentPoint),this}}class qs extends ql{constructor(t){super(t),this.uuid=ns(),this.type="Shape",this.holes=[]}getPointsHoles(t){const e=[];for(let n=0,s=this.holes.length;n<s;n++)e[n]=this.holes[n].getPoints(t);return e}extractPoints(t){return{shape:this.getPoints(t),holes:this.getPointsHoles(t)}}copy(t){super.copy(t),this.holes=[];for(let e=0,n=t.holes.length;e<n;e++){const s=t.holes[e];this.holes.push(s.clone())}return this}toJSON(){const t=super.toJSON();t.uuid=this.uuid,t.holes=[];for(let e=0,n=this.holes.length;e<n;e++){const s=this.holes[e];t.holes.push(s.toJSON())}return t}fromJSON(t){super.fromJSON(t),this.uuid=t.uuid,this.holes=[];for(let e=0,n=t.holes.length;e<n;e++){const s=t.holes[e];this.holes.push(new ql().fromJSON(s))}return this}}function Nf(i,t,e=2){const n=t&&t.length,s=n?t[0]*e:i.length;let r=Th(i,0,s,e,!0);const o=[];if(!r||r.next===r.prev)return o;let a,l,c;if(n&&(r=kf(i,t,r,e)),i.length>80*e){a=i[0],l=i[1];let h=a,f=l;for(let u=e;u<s;u+=e){const d=i[u],g=i[u+1];d<a&&(a=d),g<l&&(l=g),d>h&&(h=d),g>f&&(f=g)}c=Math.max(h-a,f-l),c=c!==0?32767/c:0}return Ar(r,o,e,a,l,c,0),o}function Th(i,t,e,n,s){let r;if(s===Jf(i,t,e,n)>0)for(let o=t;o<e;o+=n)r=Yl(o/n|0,i[o],i[o+1],r);else for(let o=e-n;o>=t;o-=n)r=Yl(o/n|0,i[o],i[o+1],r);return r&&Gs(r,r.next)&&(Rr(r),r=r.next),r}function ts(i,t){if(!i)return i;t||(t=i);let e=i,n;do if(n=!1,!e.steiner&&(Gs(e,e.next)||Oe(e.prev,e,e.next)===0)){if(Rr(e),e=t=e.prev,e===e.next)break;n=!0}else e=e.next;while(n||e!==t);return t}function Ar(i,t,e,n,s,r,o){if(!i)return;!o&&r&&Xf(i,n,s,r);let a=i;for(;i.prev!==i.next;){const l=i.prev,c=i.next;if(r?Of(i,n,s,r):Ff(i)){t.push(l.i,i.i,c.i),Rr(i),i=c.next,a=c.next;continue}if(i=c,i===a){o?o===1?(i=zf(ts(i),t),Ar(i,t,e,n,s,r,2)):o===2&&Bf(i,t,e,n,s,r):Ar(ts(i),t,e,n,s,r,1);break}}}function Ff(i){const t=i.prev,e=i,n=i.next;if(Oe(t,e,n)>=0)return!1;const s=t.x,r=e.x,o=n.x,a=t.y,l=e.y,c=n.y,h=Math.min(s,r,o),f=Math.min(a,l,c),u=Math.max(s,r,o),d=Math.max(a,l,c);let g=n.next;for(;g!==t;){if(g.x>=h&&g.x<=u&&g.y>=f&&g.y<=d&&cr(s,a,r,l,o,c,g.x,g.y)&&Oe(g.prev,g,g.next)>=0)return!1;g=g.next}return!0}function Of(i,t,e,n){const s=i.prev,r=i,o=i.next;if(Oe(s,r,o)>=0)return!1;const a=s.x,l=r.x,c=o.x,h=s.y,f=r.y,u=o.y,d=Math.min(a,l,c),g=Math.min(h,f,u),x=Math.max(a,l,c),p=Math.max(h,f,u),m=R0(d,g,t,e,n),_=R0(x,p,t,e,n);let M=i.prevZ,y=i.nextZ;for(;M&&M.z>=m&&y&&y.z<=_;){if(M.x>=d&&M.x<=x&&M.y>=g&&M.y<=p&&M!==s&&M!==o&&cr(a,h,l,f,c,u,M.x,M.y)&&Oe(M.prev,M,M.next)>=0||(M=M.prevZ,y.x>=d&&y.x<=x&&y.y>=g&&y.y<=p&&y!==s&&y!==o&&cr(a,h,l,f,c,u,y.x,y.y)&&Oe(y.prev,y,y.next)>=0))return!1;y=y.nextZ}for(;M&&M.z>=m;){if(M.x>=d&&M.x<=x&&M.y>=g&&M.y<=p&&M!==s&&M!==o&&cr(a,h,l,f,c,u,M.x,M.y)&&Oe(M.prev,M,M.next)>=0)return!1;M=M.prevZ}for(;y&&y.z<=_;){if(y.x>=d&&y.x<=x&&y.y>=g&&y.y<=p&&y!==s&&y!==o&&cr(a,h,l,f,c,u,y.x,y.y)&&Oe(y.prev,y,y.next)>=0)return!1;y=y.nextZ}return!0}function zf(i,t){let e=i;do{const n=e.prev,s=e.next.next;!Gs(n,s)&&Ch(n,e,e.next,s)&&Cr(n,s)&&Cr(s,n)&&(t.push(n.i,e.i,s.i),Rr(e),Rr(e.next),e=i=s),e=e.next}while(e!==i);return ts(e)}function Bf(i,t,e,n,s,r){let o=i;do{let a=o.next.next;for(;a!==o.prev;){if(o.i!==a.i&&jf(o,a)){let l=Rh(o,a);o=ts(o,o.next),l=ts(l,l.next),Ar(o,t,e,n,s,r,0),Ar(l,t,e,n,s,r,0);return}a=a.next}o=o.next}while(o!==i)}function kf(i,t,e,n){const s=[];for(let r=0,o=t.length;r<o;r++){const a=t[r]*n,l=r<o-1?t[r+1]*n:i.length,c=Th(i,a,l,n,!1);c===c.next&&(c.steiner=!0),s.push(Yf(c))}s.sort(Vf);for(let r=0;r<s.length;r++)e=Gf(s[r],e);return e}function Vf(i,t){let e=i.x-t.x;if(e===0&&(e=i.y-t.y,e===0)){const n=(i.next.y-i.y)/(i.next.x-i.x),s=(t.next.y-t.y)/(t.next.x-t.x);e=n-s}return e}function Gf(i,t){const e=Hf(i,t);if(!e)return t;const n=Rh(e,i);return ts(n,n.next),ts(e,e.next)}function Hf(i,t){let e=t;const n=i.x,s=i.y;let r=-1/0,o;if(Gs(i,e))return e;do{if(Gs(i,e.next))return e.next;if(s<=e.y&&s>=e.next.y&&e.next.y!==e.y){const f=e.x+(s-e.y)*(e.next.x-e.x)/(e.next.y-e.y);if(f<=n&&f>r&&(r=f,o=e.x<e.next.x?e:e.next,f===n))return o}e=e.next}while(e!==t);if(!o)return null;const a=o,l=o.x,c=o.y;let h=1/0;e=o;do{if(n>=e.x&&e.x>=l&&n!==e.x&&Ah(s<c?n:r,s,l,c,s<c?r:n,s,e.x,e.y)){const f=Math.abs(s-e.y)/(n-e.x);Cr(e,i)&&(f<h||f===h&&(e.x>o.x||e.x===o.x&&Wf(o,e)))&&(o=e,h=f)}e=e.next}while(e!==a);return o}function Wf(i,t){return Oe(i.prev,i,t.prev)<0&&Oe(t.next,i,i.next)<0}function Xf(i,t,e,n){let s=i;do s.z===0&&(s.z=R0(s.x,s.y,t,e,n)),s.prevZ=s.prev,s.nextZ=s.next,s=s.next;while(s!==i);s.prevZ.nextZ=null,s.prevZ=null,qf(s)}function qf(i){let t,e=1;do{let n=i,s;i=null;let r=null;for(t=0;n;){t++;let o=n,a=0;for(let c=0;c<e&&(a++,o=o.nextZ,!!o);c++);let l=e;for(;a>0||l>0&&o;)a!==0&&(l===0||!o||n.z<=o.z)?(s=n,n=n.nextZ,a--):(s=o,o=o.nextZ,l--),r?r.nextZ=s:i=s,s.prevZ=r,r=s;n=o}r.nextZ=null,e*=2}while(t>1);return i}function R0(i,t,e,n,s){return i=(i-e)*s|0,t=(t-n)*s|0,i=(i|i<<8)&16711935,i=(i|i<<4)&252645135,i=(i|i<<2)&858993459,i=(i|i<<1)&1431655765,t=(t|t<<8)&16711935,t=(t|t<<4)&252645135,t=(t|t<<2)&858993459,t=(t|t<<1)&1431655765,i|t<<1}function Yf(i){let t=i,e=i;do(t.x<e.x||t.x===e.x&&t.y<e.y)&&(e=t),t=t.next;while(t!==i);return e}function Ah(i,t,e,n,s,r,o,a){return(s-o)*(t-a)>=(i-o)*(r-a)&&(i-o)*(n-a)>=(e-o)*(t-a)&&(e-o)*(r-a)>=(s-o)*(n-a)}function cr(i,t,e,n,s,r,o,a){return!(i===o&&t===a)&&Ah(i,t,e,n,s,r,o,a)}function jf(i,t){return i.next.i!==t.i&&i.prev.i!==t.i&&!Zf(i,t)&&(Cr(i,t)&&Cr(t,i)&&Kf(i,t)&&(Oe(i.prev,i,t.prev)||Oe(i,t.prev,t))||Gs(i,t)&&Oe(i.prev,i,i.next)>0&&Oe(t.prev,t,t.next)>0)}function Oe(i,t,e){return(t.y-i.y)*(e.x-t.x)-(t.x-i.x)*(e.y-t.y)}function Gs(i,t){return i.x===t.x&&i.y===t.y}function Ch(i,t,e,n){const s=ro(Oe(i,t,e)),r=ro(Oe(i,t,n)),o=ro(Oe(e,n,i)),a=ro(Oe(e,n,t));return!!(s!==r&&o!==a||s===0&&so(i,e,t)||r===0&&so(i,n,t)||o===0&&so(e,i,n)||a===0&&so(e,t,n))}function so(i,t,e){return t.x<=Math.max(i.x,e.x)&&t.x>=Math.min(i.x,e.x)&&t.y<=Math.max(i.y,e.y)&&t.y>=Math.min(i.y,e.y)}function ro(i){return i>0?1:i<0?-1:0}function Zf(i,t){let e=i;do{if(e.i!==i.i&&e.next.i!==i.i&&e.i!==t.i&&e.next.i!==t.i&&Ch(e,e.next,i,t))return!0;e=e.next}while(e!==i);return!1}function Cr(i,t){return Oe(i.prev,i,i.next)<0?Oe(i,t,i.next)>=0&&Oe(i,i.prev,t)>=0:Oe(i,t,i.prev)<0||Oe(i,i.next,t)<0}function Kf(i,t){let e=i,n=!1;const s=(i.x+t.x)/2,r=(i.y+t.y)/2;do e.y>r!=e.next.y>r&&e.next.y!==e.y&&s<(e.next.x-e.x)*(r-e.y)/(e.next.y-e.y)+e.x&&(n=!n),e=e.next;while(e!==i);return n}function Rh(i,t){const e=P0(i.i,i.x,i.y),n=P0(t.i,t.x,t.y),s=i.next,r=t.prev;return i.next=t,t.prev=i,e.next=s,s.prev=e,n.next=e,e.prev=n,r.next=n,n.prev=r,n}function Yl(i,t,e,n){const s=P0(i,t,e);return n?(s.next=n.next,s.prev=n,n.next.prev=s,n.next=s):(s.prev=s,s.next=s),s}function Rr(i){i.next.prev=i.prev,i.prev.next=i.next,i.prevZ&&(i.prevZ.nextZ=i.nextZ),i.nextZ&&(i.nextZ.prevZ=i.prevZ)}function P0(i,t,e){return{i,x:t,y:e,prev:null,next:null,z:0,prevZ:null,nextZ:null,steiner:!1}}function Jf(i,t,e,n){let s=0;for(let r=t,o=e-n;r<e;r+=n)s+=(i[o]-i[r])*(i[r+1]+i[o+1]),o=r;return s}class $f{static triangulate(t,e,n=2){return Nf(t,e,n)}}class In{static area(t){const e=t.length;let n=0;for(let s=e-1,r=0;r<e;s=r++)n+=t[s].x*t[r].y-t[r].x*t[s].y;return n*.5}static isClockWise(t){return In.area(t)<0}static triangulateShape(t,e){const n=[],s=[],r=[];jl(t),Zl(n,t);let o=t.length;e.forEach(jl);for(let l=0;l<e.length;l++)s.push(o),o+=e[l].length,Zl(n,e[l]);const a=$f.triangulate(n,s);for(let l=0;l<a.length;l+=3)r.push(a.slice(l,l+3));return r}}function jl(i){const t=i.length;t>2&&i[t-1].equals(i[0])&&i.pop()}function Zl(i,t){for(let e=0;e<t.length;e++)i.push(t[e].x),i.push(t[e].y)}class Ir extends _e{constructor(t=new qs([new Tt(.5,.5),new Tt(-.5,.5),new Tt(-.5,-.5),new Tt(.5,-.5)]),e={}){super(),this.type="ExtrudeGeometry",this.parameters={shapes:t,options:e},t=Array.isArray(t)?t:[t];const n=this,s=[],r=[];for(let a=0,l=t.length;a<l;a++){const c=t[a];o(c)}this.setAttribute("position",new $t(s,3)),this.setAttribute("uv",new $t(r,2)),this.computeVertexNormals();function o(a){const l=[],c=e.curveSegments!==void 0?e.curveSegments:12,h=e.steps!==void 0?e.steps:1,f=e.depth!==void 0?e.depth:1;let u=e.bevelEnabled!==void 0?e.bevelEnabled:!0,d=e.bevelThickness!==void 0?e.bevelThickness:.2,g=e.bevelSize!==void 0?e.bevelSize:d-.1,x=e.bevelOffset!==void 0?e.bevelOffset:0,p=e.bevelSegments!==void 0?e.bevelSegments:3;const m=e.extrudePath,_=e.UVGenerator!==void 0?e.UVGenerator:Qf;let M,y=!1,T,A,C,v;if(m){M=m.getSpacedPoints(h),y=!0,u=!1;const J=m.isCatmullRomCurve3?m.closed:!1;T=m.computeFrenetFrames(h,J),A=new O,C=new O,v=new O}u||(p=0,d=0,g=0,x=0);const b=a.extractPoints(c);let F=b.shape;const P=b.holes;if(!In.isClockWise(F)){F=F.reverse();for(let J=0,at=P.length;J<at;J++){const Q=P[J];In.isClockWise(Q)&&(P[J]=Q.reverse())}}function k(J){const Q=10000000000000001e-36;let lt=J[0];for(let R=1;R<=J.length;R++){const yt=R%J.length,L=J[yt],$=L.x-lt.x,B=L.y-lt.y,w=$*$+B*B,S=Math.max(Math.abs(L.x),Math.abs(L.y),Math.abs(lt.x),Math.abs(lt.y)),z=Q*S*S;if(w<=z){J.splice(yt,1),R--;continue}lt=L}}k(F),P.forEach(k);const V=P.length,N=F;for(let J=0;J<V;J++){const at=P[J];F=F.concat(at)}function I(J,at,Q){return at||Me("ExtrudeGeometry: vec does not exist"),J.clone().addScaledVector(at,Q)}const U=F.length;function W(J,at,Q){let lt,R,yt;const L=J.x-at.x,$=J.y-at.y,B=Q.x-J.x,w=Q.y-J.y,S=L*L+$*$,z=L*w-$*B;if(Math.abs(z)>Number.EPSILON){const Z=Math.sqrt(S),tt=Math.sqrt(B*B+w*w),ct=at.x-$/Z,gt=at.y+L/Z,_t=Q.x-w/tt,Dt=Q.y+B/tt,Bt=((_t-ct)*w-(Dt-gt)*B)/(L*w-$*B);lt=ct+L*Bt-J.x,R=gt+$*Bt-J.y;const St=lt*lt+R*R;if(St<=2)return new Tt(lt,R);yt=Math.sqrt(St/2)}else{let Z=!1;L>Number.EPSILON?B>Number.EPSILON&&(Z=!0):L<-Number.EPSILON?B<-Number.EPSILON&&(Z=!0):Math.sign($)===Math.sign(w)&&(Z=!0),Z?(lt=-$,R=L,yt=Math.sqrt(S)):(lt=L,R=$,yt=Math.sqrt(S/2))}return new Tt(lt/yt,R/yt)}const K=[];for(let J=0,at=N.length,Q=at-1,lt=J+1;J<at;J++,Q++,lt++)Q===at&&(Q=0),lt===at&&(lt=0),K[J]=W(N[J],N[Q],N[lt]);const j=[];let ut,xt=K.concat();for(let J=0,at=V;J<at;J++){const Q=P[J];ut=[];for(let lt=0,R=Q.length,yt=R-1,L=lt+1;lt<R;lt++,yt++,L++)yt===R&&(yt=0),L===R&&(L=0),ut[lt]=W(Q[lt],Q[yt],Q[L]);j.push(ut),xt=xt.concat(ut)}let Ct;if(p===0)Ct=In.triangulateShape(N,P);else{const J=[],at=[];for(let Q=0;Q<p;Q++){const lt=Q/p,R=d*Math.cos(lt*Math.PI/2),yt=g*Math.sin(lt*Math.PI/2)+x;for(let L=0,$=N.length;L<$;L++){const B=I(N[L],K[L],yt);Ut(B.x,B.y,-R),lt===0&&J.push(B)}for(let L=0,$=V;L<$;L++){const B=P[L];ut=j[L];const w=[];for(let S=0,z=B.length;S<z;S++){const Z=I(B[S],ut[S],yt);Ut(Z.x,Z.y,-R),lt===0&&w.push(Z)}lt===0&&at.push(w)}}Ct=In.triangulateShape(J,at)}const Lt=Ct.length,Yt=g+x;for(let J=0;J<U;J++){const at=u?I(F[J],xt[J],Yt):F[J];y?(C.copy(T.normals[0]).multiplyScalar(at.x),A.copy(T.binormals[0]).multiplyScalar(at.y),v.copy(M[0]).add(C).add(A),Ut(v.x,v.y,v.z)):Ut(at.x,at.y,0)}for(let J=1;J<=h;J++)for(let at=0;at<U;at++){const Q=u?I(F[at],xt[at],Yt):F[at];y?(C.copy(T.normals[J]).multiplyScalar(Q.x),A.copy(T.binormals[J]).multiplyScalar(Q.y),v.copy(M[J]).add(C).add(A),Ut(v.x,v.y,v.z)):Ut(Q.x,Q.y,f/h*J)}for(let J=p-1;J>=0;J--){const at=J/p,Q=d*Math.cos(at*Math.PI/2),lt=g*Math.sin(at*Math.PI/2)+x;for(let R=0,yt=N.length;R<yt;R++){const L=I(N[R],K[R],lt);Ut(L.x,L.y,f+Q)}for(let R=0,yt=P.length;R<yt;R++){const L=P[R];ut=j[R];for(let $=0,B=L.length;$<B;$++){const w=I(L[$],ut[$],lt);y?Ut(w.x,w.y+M[h-1].y,M[h-1].x+Q):Ut(w.x,w.y,f+Q)}}}ot(),pt();function ot(){const J=s.length/3;if(u){let at=0,Q=U*at;for(let lt=0;lt<Lt;lt++){const R=Ct[lt];q(R[2]+Q,R[1]+Q,R[0]+Q)}at=h+p*2,Q=U*at;for(let lt=0;lt<Lt;lt++){const R=Ct[lt];q(R[0]+Q,R[1]+Q,R[2]+Q)}}else{for(let at=0;at<Lt;at++){const Q=Ct[at];q(Q[2],Q[1],Q[0])}for(let at=0;at<Lt;at++){const Q=Ct[at];q(Q[0]+U*h,Q[1]+U*h,Q[2]+U*h)}}n.addGroup(J,s.length/3-J,0)}function pt(){const J=s.length/3;let at=0;vt(N,at),at+=N.length;for(let Q=0,lt=P.length;Q<lt;Q++){const R=P[Q];vt(R,at),at+=R.length}n.addGroup(J,s.length/3-J,1)}function vt(J,at){let Q=J.length;for(;--Q>=0;){const lt=Q;let R=Q-1;R<0&&(R=J.length-1);for(let yt=0,L=h+p*2;yt<L;yt++){const $=U*yt,B=U*(yt+1),w=at+lt+$,S=at+R+$,z=at+R+B,Z=at+lt+B;H(w,S,z,Z)}}}function Ut(J,at,Q){l.push(J),l.push(at),l.push(Q)}function q(J,at,Q){mt(J),mt(at),mt(Q);const lt=s.length/3,R=_.generateTopUV(n,s,lt-3,lt-2,lt-1);dt(R[0]),dt(R[1]),dt(R[2])}function H(J,at,Q,lt){mt(J),mt(at),mt(lt),mt(at),mt(Q),mt(lt);const R=s.length/3,yt=_.generateSideWallUV(n,s,R-6,R-3,R-2,R-1);dt(yt[0]),dt(yt[1]),dt(yt[3]),dt(yt[1]),dt(yt[2]),dt(yt[3])}function mt(J){s.push(l[J*3+0]),s.push(l[J*3+1]),s.push(l[J*3+2])}function dt(J){r.push(J.x),r.push(J.y)}}}copy(t){return super.copy(t),this.parameters=Object.assign({},t.parameters),this}toJSON(){const t=super.toJSON(),e=this.parameters.shapes,n=this.parameters.options;return t1(e,n,t)}static fromJSON(t,e){const n=[];for(let r=0,o=t.shapes.length;r<o;r++){const a=e[t.shapes[r]];n.push(a)}const s=t.options.extrudePath;return s!==void 0&&(t.options.extrudePath=new Io[s.type]().fromJSON(s)),new Ir(n,t.options)}}const Qf={generateTopUV:function(i,t,e,n,s){const r=t[e*3],o=t[e*3+1],a=t[n*3],l=t[n*3+1],c=t[s*3],h=t[s*3+1];return[new Tt(r,o),new Tt(a,l),new Tt(c,h)]},generateSideWallUV:function(i,t,e,n,s,r){const o=t[e*3],a=t[e*3+1],l=t[e*3+2],c=t[n*3],h=t[n*3+1],f=t[n*3+2],u=t[s*3],d=t[s*3+1],g=t[s*3+2],x=t[r*3],p=t[r*3+1],m=t[r*3+2];return Math.abs(a-h)<Math.abs(o-c)?[new Tt(o,1-l),new Tt(c,1-f),new Tt(u,1-g),new Tt(x,1-m)]:[new Tt(a,1-l),new Tt(h,1-f),new Tt(d,1-g),new Tt(p,1-m)]}};function t1(i,t,e){if(e.shapes=[],Array.isArray(i))for(let n=0,s=i.length;n<s;n++){const r=i[n];e.shapes.push(r.uuid)}else e.shapes.push(i.uuid);return e.options=Object.assign({},t),t.extrudePath!==void 0&&(e.options.extrudePath=t.extrudePath.toJSON()),e}class Fi extends tl{constructor(t=1,e=0){const n=(1+Math.sqrt(5))/2,s=[-1,n,0,1,n,0,-1,-n,0,1,-n,0,0,-1,n,0,1,n,0,-1,-n,0,1,-n,n,0,-1,n,0,1,-n,0,-1,-n,0,1],r=[0,11,5,0,5,1,0,1,7,0,7,10,0,10,11,1,5,9,5,11,4,11,10,2,10,7,6,7,1,8,3,9,4,3,4,2,3,2,6,3,6,8,3,8,9,4,9,5,2,4,11,6,2,10,8,6,7,9,8,1];super(s,r,t,e),this.type="IcosahedronGeometry",this.parameters={radius:t,detail:e}}static fromJSON(t){return new Fi(t.radius,t.detail)}}class Un extends _e{constructor(t=1,e=1,n=1,s=1){super(),this.type="PlaneGeometry",this.parameters={width:t,height:e,widthSegments:n,heightSegments:s};const r=t/2,o=e/2,a=Math.floor(n),l=Math.floor(s),c=a+1,h=l+1,f=t/a,u=e/l,d=[],g=[],x=[],p=[];for(let m=0;m<h;m++){const _=m*u-o;for(let M=0;M<c;M++){const y=M*f-r;g.push(y,-_,0),x.push(0,0,1),p.push(M/a),p.push(1-m/l)}}for(let m=0;m<l;m++)for(let _=0;_<a;_++){const M=_+c*m,y=_+c*(m+1),T=_+1+c*(m+1),A=_+1+c*m;d.push(M,y,A),d.push(y,T,A)}this.setIndex(d),this.setAttribute("position",new $t(g,3)),this.setAttribute("normal",new $t(x,3)),this.setAttribute("uv",new $t(p,2))}copy(t){return super.copy(t),this.parameters=Object.assign({},t.parameters),this}static fromJSON(t){return new Un(t.width,t.height,t.widthSegments,t.heightSegments)}}class Hs extends _e{constructor(t=new qs([new Tt(0,.5),new Tt(-.5,-.5),new Tt(.5,-.5)]),e=12){super(),this.type="ShapeGeometry",this.parameters={shapes:t,curveSegments:e};const n=[],s=[],r=[],o=[];let a=0,l=0;if(Array.isArray(t)===!1)c(t);else for(let h=0;h<t.length;h++)c(t[h]),this.addGroup(a,l,h),a+=l,l=0;this.setIndex(n),this.setAttribute("position",new $t(s,3)),this.setAttribute("normal",new $t(r,3)),this.setAttribute("uv",new $t(o,2));function c(h){const f=s.length/3,u=h.extractPoints(e);let d=u.shape;const g=u.holes;In.isClockWise(d)===!1&&(d=d.reverse());for(let p=0,m=g.length;p<m;p++){const _=g[p];In.isClockWise(_)===!0&&(g[p]=_.reverse())}const x=In.triangulateShape(d,g);for(let p=0,m=g.length;p<m;p++){const _=g[p];d=d.concat(_)}for(let p=0,m=d.length;p<m;p++){const _=d[p];s.push(_.x,_.y,0),r.push(0,0,1),o.push(_.x,_.y)}for(let p=0,m=x.length;p<m;p++){const _=x[p],M=_[0]+f,y=_[1]+f,T=_[2]+f;n.push(M,y,T),l+=3}}}copy(t){return super.copy(t),this.parameters=Object.assign({},t.parameters),this}toJSON(){const t=super.toJSON(),e=this.parameters.shapes;return e1(e,t)}static fromJSON(t,e){const n=[];for(let s=0,r=t.shapes.length;s<r;s++){const o=e[t.shapes[s]];n.push(o)}return new Hs(n,t.curveSegments)}}function e1(i,t){if(t.shapes=[],Array.isArray(i))for(let e=0,n=i.length;e<n;e++){const s=i[e];t.shapes.push(s.uuid)}else t.shapes.push(i.uuid);return t}class Ws extends _e{constructor(t=1,e=32,n=16,s=0,r=Math.PI*2,o=0,a=Math.PI){super(),this.type="SphereGeometry",this.parameters={radius:t,widthSegments:e,heightSegments:n,phiStart:s,phiLength:r,thetaStart:o,thetaLength:a},e=Math.max(3,Math.floor(e)),n=Math.max(2,Math.floor(n));const l=Math.min(o+a,Math.PI);let c=0;const h=[],f=new O,u=new O,d=[],g=[],x=[],p=[];for(let m=0;m<=n;m++){const _=[],M=m/n;let y=0;m===0&&o===0?y=.5/e:m===n&&l===Math.PI&&(y=-.5/e);for(let T=0;T<=e;T++){const A=T/e;f.x=-t*Math.cos(s+A*r)*Math.sin(o+M*a),f.y=t*Math.cos(o+M*a),f.z=t*Math.sin(s+A*r)*Math.sin(o+M*a),g.push(f.x,f.y,f.z),u.copy(f).normalize(),x.push(u.x,u.y,u.z),p.push(A+y,1-M),_.push(c++)}h.push(_)}for(let m=0;m<n;m++)for(let _=0;_<e;_++){const M=h[m][_+1],y=h[m][_],T=h[m+1][_],A=h[m+1][_+1];(m!==0||o>0)&&d.push(M,y,A),(m!==n-1||l<Math.PI)&&d.push(y,T,A)}this.setIndex(d),this.setAttribute("position",new $t(g,3)),this.setAttribute("normal",new $t(x,3)),this.setAttribute("uv",new $t(p,2))}copy(t){return super.copy(t),this.parameters=Object.assign({},t.parameters),this}static fromJSON(t){return new Ws(t.radius,t.widthSegments,t.heightSegments,t.phiStart,t.phiLength,t.thetaStart,t.thetaLength)}}class Uo extends _e{constructor(t=new wh(new O(-1,-1,0),new O(-1,1,0),new O(1,1,0)),e=64,n=1,s=8,r=!1){super(),this.type="TubeGeometry",this.parameters={path:t,tubularSegments:e,radius:n,radialSegments:s,closed:r};const o=t.computeFrenetFrames(e,r);this.tangents=o.tangents,this.normals=o.normals,this.binormals=o.binormals;const a=new O,l=new O,c=new Tt;let h=new O;const f=[],u=[],d=[],g=[];x(),this.setIndex(g),this.setAttribute("position",new $t(f,3)),this.setAttribute("normal",new $t(u,3)),this.setAttribute("uv",new $t(d,2));function x(){for(let M=0;M<e;M++)p(M);p(r===!1?e:0),_(),m()}function p(M){h=t.getPointAt(M/e,h);const y=o.normals[M],T=o.binormals[M];for(let A=0;A<=s;A++){const C=A/s*Math.PI*2,v=Math.sin(C),b=-Math.cos(C);l.x=b*y.x+v*T.x,l.y=b*y.y+v*T.y,l.z=b*y.z+v*T.z,l.normalize(),u.push(l.x,l.y,l.z),a.x=h.x+n*l.x,a.y=h.y+n*l.y,a.z=h.z+n*l.z,f.push(a.x,a.y,a.z)}}function m(){for(let M=1;M<=e;M++)for(let y=1;y<=s;y++){const T=(s+1)*(M-1)+(y-1),A=(s+1)*M+(y-1),C=(s+1)*M+y,v=(s+1)*(M-1)+y;g.push(T,A,v),g.push(A,C,v)}}function _(){for(let M=0;M<=e;M++)for(let y=0;y<=s;y++)c.x=M/e,c.y=y/s,d.push(c.x,c.y)}}copy(t){return super.copy(t),this.parameters=Object.assign({},t.parameters),this}toJSON(){const t=super.toJSON();return t.path=this.parameters.path.toJSON(),t}static fromJSON(t){return new Uo(new Io[t.path.type]().fromJSON(t.path),t.tubularSegments,t.radius,t.radialSegments,t.closed)}}function Xs(i){const t={};for(const e in i){t[e]={};for(const n in i[e]){const s=i[e][n];s&&(s.isColor||s.isMatrix3||s.isMatrix4||s.isVector2||s.isVector3||s.isVector4||s.isTexture||s.isQuaternion)?s.isRenderTargetTexture?(le("UniformsUtils: Textures of render targets cannot be cloned via cloneUniforms() or mergeUniforms()."),t[e][n]=null):t[e][n]=s.clone():Array.isArray(s)?t[e][n]=s.slice():t[e][n]=s}}return t}function mn(i){const t={};for(let e=0;e<i.length;e++){const n=Xs(i[e]);for(const s in n)t[s]=n[s]}return t}function n1(i){const t=[];for(let e=0;e<i.length;e++)t.push(i[e].clone());return t}function Ph(i){const t=i.getRenderTarget();return t===null?i.outputColorSpace:t.isXRRenderTarget===!0?t.texture.colorSpace:ye.workingColorSpace}const i1={clone:Xs,merge:mn};var s1=`void main() {
	gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
}`,r1=`void main() {
	gl_FragColor = vec4( 1.0, 0.0, 0.0, 1.0 );
}`;class fn extends rs{constructor(t){super(),this.isShaderMaterial=!0,this.type="ShaderMaterial",this.defines={},this.uniforms={},this.uniformsGroups=[],this.vertexShader=s1,this.fragmentShader=r1,this.linewidth=1,this.wireframe=!1,this.wireframeLinewidth=1,this.fog=!1,this.lights=!1,this.clipping=!1,this.forceSinglePass=!0,this.extensions={clipCullDistance:!1,multiDraw:!1},this.defaultAttributeValues={color:[1,1,1],uv:[0,0],uv1:[0,0]},this.index0AttributeName=void 0,this.uniformsNeedUpdate=!1,this.glslVersion=null,t!==void 0&&this.setValues(t)}copy(t){return super.copy(t),this.fragmentShader=t.fragmentShader,this.vertexShader=t.vertexShader,this.uniforms=Xs(t.uniforms),this.uniformsGroups=n1(t.uniformsGroups),this.defines=Object.assign({},t.defines),this.wireframe=t.wireframe,this.wireframeLinewidth=t.wireframeLinewidth,this.fog=t.fog,this.lights=t.lights,this.clipping=t.clipping,this.extensions=Object.assign({},t.extensions),this.glslVersion=t.glslVersion,this.defaultAttributeValues=Object.assign({},t.defaultAttributeValues),this.index0AttributeName=t.index0AttributeName,this.uniformsNeedUpdate=t.uniformsNeedUpdate,this}toJSON(t){const e=super.toJSON(t);e.glslVersion=this.glslVersion,e.uniforms={};for(const s in this.uniforms){const o=this.uniforms[s].value;o&&o.isTexture?e.uniforms[s]={type:"t",value:o.toJSON(t).uuid}:o&&o.isColor?e.uniforms[s]={type:"c",value:o.getHex()}:o&&o.isVector2?e.uniforms[s]={type:"v2",value:o.toArray()}:o&&o.isVector3?e.uniforms[s]={type:"v3",value:o.toArray()}:o&&o.isVector4?e.uniforms[s]={type:"v4",value:o.toArray()}:o&&o.isMatrix3?e.uniforms[s]={type:"m3",value:o.toArray()}:o&&o.isMatrix4?e.uniforms[s]={type:"m4",value:o.toArray()}:e.uniforms[s]={value:o}}Object.keys(this.defines).length>0&&(e.defines=this.defines),e.vertexShader=this.vertexShader,e.fragmentShader=this.fragmentShader,e.lights=this.lights,e.clipping=this.clipping;const n={};for(const s in this.extensions)this.extensions[s]===!0&&(n[s]=!0);return Object.keys(n).length>0&&(e.extensions=n),e}}class o1 extends fn{constructor(t){super(t),this.isRawShaderMaterial=!0,this.type="RawShaderMaterial"}}class Gt extends rs{constructor(t){super(),this.isMeshStandardMaterial=!0,this.type="MeshStandardMaterial",this.defines={STANDARD:""},this.color=new oe(16777215),this.roughness=1,this.metalness=0,this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.emissive=new oe(0),this.emissiveIntensity=1,this.emissiveMap=null,this.bumpMap=null,this.bumpScale=1,this.normalMap=null,this.normalMapType=ch,this.normalScale=new Tt(1,1),this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.roughnessMap=null,this.metalnessMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new ni,this.envMapIntensity=1,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap="round",this.wireframeLinejoin="round",this.flatShading=!1,this.fog=!0,this.setValues(t)}copy(t){return super.copy(t),this.defines={STANDARD:""},this.color.copy(t.color),this.roughness=t.roughness,this.metalness=t.metalness,this.map=t.map,this.lightMap=t.lightMap,this.lightMapIntensity=t.lightMapIntensity,this.aoMap=t.aoMap,this.aoMapIntensity=t.aoMapIntensity,this.emissive.copy(t.emissive),this.emissiveMap=t.emissiveMap,this.emissiveIntensity=t.emissiveIntensity,this.bumpMap=t.bumpMap,this.bumpScale=t.bumpScale,this.normalMap=t.normalMap,this.normalMapType=t.normalMapType,this.normalScale.copy(t.normalScale),this.displacementMap=t.displacementMap,this.displacementScale=t.displacementScale,this.displacementBias=t.displacementBias,this.roughnessMap=t.roughnessMap,this.metalnessMap=t.metalnessMap,this.alphaMap=t.alphaMap,this.envMap=t.envMap,this.envMapRotation.copy(t.envMapRotation),this.envMapIntensity=t.envMapIntensity,this.wireframe=t.wireframe,this.wireframeLinewidth=t.wireframeLinewidth,this.wireframeLinecap=t.wireframeLinecap,this.wireframeLinejoin=t.wireframeLinejoin,this.flatShading=t.flatShading,this.fog=t.fog,this}}class a1 extends rs{constructor(t){super(),this.isMeshDepthMaterial=!0,this.type="MeshDepthMaterial",this.depthPacking=wu,this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.wireframe=!1,this.wireframeLinewidth=1,this.setValues(t)}copy(t){return super.copy(t),this.depthPacking=t.depthPacking,this.map=t.map,this.alphaMap=t.alphaMap,this.displacementMap=t.displacementMap,this.displacementScale=t.displacementScale,this.displacementBias=t.displacementBias,this.wireframe=t.wireframe,this.wireframeLinewidth=t.wireframeLinewidth,this}}class l1 extends rs{constructor(t){super(),this.isMeshDistanceMaterial=!0,this.type="MeshDistanceMaterial",this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.setValues(t)}copy(t){return super.copy(t),this.map=t.map,this.alphaMap=t.alphaMap,this.displacementMap=t.displacementMap,this.displacementScale=t.displacementScale,this.displacementBias=t.displacementBias,this}}class il extends Ne{constructor(t,e=1){super(),this.isLight=!0,this.type="Light",this.color=new oe(t),this.intensity=e}dispose(){this.dispatchEvent({type:"dispose"})}copy(t,e){return super.copy(t,e),this.color.copy(t.color),this.intensity=t.intensity,this}toJSON(t){const e=super.toJSON(t);return e.object.color=this.color.getHex(),e.object.intensity=this.intensity,e}}class c1 extends il{constructor(t,e,n){super(t,n),this.isHemisphereLight=!0,this.type="HemisphereLight",this.position.copy(Ne.DEFAULT_UP),this.updateMatrix(),this.groundColor=new oe(e)}copy(t,e){return super.copy(t,e),this.groundColor.copy(t.groundColor),this}toJSON(t){const e=super.toJSON(t);return e.object.groundColor=this.groundColor.getHex(),e}}const ba=new Ee,Kl=new O,Jl=new O;class Dh{constructor(t){this.camera=t,this.intensity=1,this.bias=0,this.biasNode=null,this.normalBias=0,this.radius=1,this.blurSamples=8,this.mapSize=new Tt(512,512),this.mapType=Dn,this.map=null,this.mapPass=null,this.matrix=new Ee,this.autoUpdate=!0,this.needsUpdate=!1,this._frustum=new $0,this._frameExtents=new Tt(1,1),this._viewportCount=1,this._viewports=[new Be(0,0,1,1)]}getViewportCount(){return this._viewportCount}getFrustum(){return this._frustum}updateMatrices(t){const e=this.camera,n=this.matrix;Kl.setFromMatrixPosition(t.matrixWorld),e.position.copy(Kl),Jl.setFromMatrixPosition(t.target.matrixWorld),e.lookAt(Jl),e.updateMatrixWorld(),ba.multiplyMatrices(e.projectionMatrix,e.matrixWorldInverse),this._frustum.setFromProjectionMatrix(ba,e.coordinateSystem,e.reversedDepth),e.coordinateSystem===wr||e.reversedDepth?n.set(.5,0,0,.5,0,.5,0,.5,0,0,1,0,0,0,0,1):n.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1),n.multiply(ba)}getViewport(t){return this._viewports[t]}getFrameExtents(){return this._frameExtents}dispose(){this.map&&this.map.dispose(),this.mapPass&&this.mapPass.dispose()}copy(t){return this.camera=t.camera.clone(),this.intensity=t.intensity,this.bias=t.bias,this.radius=t.radius,this.autoUpdate=t.autoUpdate,this.needsUpdate=t.needsUpdate,this.normalBias=t.normalBias,this.blurSamples=t.blurSamples,this.mapSize.copy(t.mapSize),this.biasNode=t.biasNode,this}clone(){return new this.constructor().copy(this)}toJSON(){const t={};return this.intensity!==1&&(t.intensity=this.intensity),this.bias!==0&&(t.bias=this.bias),this.normalBias!==0&&(t.normalBias=this.normalBias),this.radius!==1&&(t.radius=this.radius),(this.mapSize.x!==512||this.mapSize.y!==512)&&(t.mapSize=this.mapSize.toArray()),t.camera=this.camera.toJSON(!1).object,delete t.camera.matrix,t}}const oo=new O,ao=new zn,Yn=new O;class Lh extends Ne{constructor(){super(),this.isCamera=!0,this.type="Camera",this.matrixWorldInverse=new Ee,this.projectionMatrix=new Ee,this.projectionMatrixInverse=new Ee,this.coordinateSystem=$n,this._reversedDepth=!1}get reversedDepth(){return this._reversedDepth}copy(t,e){return super.copy(t,e),this.matrixWorldInverse.copy(t.matrixWorldInverse),this.projectionMatrix.copy(t.projectionMatrix),this.projectionMatrixInverse.copy(t.projectionMatrixInverse),this.coordinateSystem=t.coordinateSystem,this}getWorldDirection(t){return super.getWorldDirection(t).negate()}updateMatrixWorld(t){super.updateMatrixWorld(t),this.matrixWorld.decompose(oo,ao,Yn),Yn.x===1&&Yn.y===1&&Yn.z===1?this.matrixWorldInverse.copy(this.matrixWorld).invert():this.matrixWorldInverse.compose(oo,ao,Yn.set(1,1,1)).invert()}updateWorldMatrix(t,e){super.updateWorldMatrix(t,e),this.matrixWorld.decompose(oo,ao,Yn),Yn.x===1&&Yn.y===1&&Yn.z===1?this.matrixWorldInverse.copy(this.matrixWorld).invert():this.matrixWorldInverse.compose(oo,ao,Yn.set(1,1,1)).invert()}clone(){return new this.constructor().copy(this)}}const Ci=new O,$l=new Tt,Ql=new Tt;class Rn extends Lh{constructor(t=50,e=1,n=.1,s=2e3){super(),this.isPerspectiveCamera=!0,this.type="PerspectiveCamera",this.fov=t,this.zoom=1,this.near=n,this.far=s,this.focus=10,this.aspect=e,this.view=null,this.filmGauge=35,this.filmOffset=0,this.updateProjectionMatrix()}copy(t,e){return super.copy(t,e),this.fov=t.fov,this.zoom=t.zoom,this.near=t.near,this.far=t.far,this.focus=t.focus,this.aspect=t.aspect,this.view=t.view===null?null:Object.assign({},t.view),this.filmGauge=t.filmGauge,this.filmOffset=t.filmOffset,this}setFocalLength(t){const e=.5*this.getFilmHeight()/t;this.fov=Er*2*Math.atan(e),this.updateProjectionMatrix()}getFocalLength(){const t=Math.tan(mr*.5*this.fov);return .5*this.getFilmHeight()/t}getEffectiveFOV(){return Er*2*Math.atan(Math.tan(mr*.5*this.fov)/this.zoom)}getFilmWidth(){return this.filmGauge*Math.min(this.aspect,1)}getFilmHeight(){return this.filmGauge/Math.max(this.aspect,1)}getViewBounds(t,e,n){Ci.set(-1,-1,.5).applyMatrix4(this.projectionMatrixInverse),e.set(Ci.x,Ci.y).multiplyScalar(-t/Ci.z),Ci.set(1,1,.5).applyMatrix4(this.projectionMatrixInverse),n.set(Ci.x,Ci.y).multiplyScalar(-t/Ci.z)}getViewSize(t,e){return this.getViewBounds(t,$l,Ql),e.subVectors(Ql,$l)}setViewOffset(t,e,n,s,r,o){this.aspect=t/e,this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=t,this.view.fullHeight=e,this.view.offsetX=n,this.view.offsetY=s,this.view.width=r,this.view.height=o,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){const t=this.near;let e=t*Math.tan(mr*.5*this.fov)/this.zoom,n=2*e,s=this.aspect*n,r=-.5*s;const o=this.view;if(this.view!==null&&this.view.enabled){const l=o.fullWidth,c=o.fullHeight;r+=o.offsetX*s/l,e-=o.offsetY*n/c,s*=o.width/l,n*=o.height/c}const a=this.filmOffset;a!==0&&(r+=t*a/this.getFilmWidth()),this.projectionMatrix.makePerspective(r,r+s,e,e-n,t,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(t){const e=super.toJSON(t);return e.object.fov=this.fov,e.object.zoom=this.zoom,e.object.near=this.near,e.object.far=this.far,e.object.focus=this.focus,e.object.aspect=this.aspect,this.view!==null&&(e.object.view=Object.assign({},this.view)),e.object.filmGauge=this.filmGauge,e.object.filmOffset=this.filmOffset,e}}class h1 extends Dh{constructor(){super(new Rn(90,1,.5,500)),this.isPointLightShadow=!0}}class u1 extends il{constructor(t,e,n=0,s=2){super(t,e),this.isPointLight=!0,this.type="PointLight",this.distance=n,this.decay=s,this.shadow=new h1}get power(){return this.intensity*4*Math.PI}set power(t){this.intensity=t/(4*Math.PI)}dispose(){super.dispose(),this.shadow.dispose()}copy(t,e){return super.copy(t,e),this.distance=t.distance,this.decay=t.decay,this.shadow=t.shadow.clone(),this}toJSON(t){const e=super.toJSON(t);return e.object.distance=this.distance,e.object.decay=this.decay,e.object.shadow=this.shadow.toJSON(),e}}class sl extends Lh{constructor(t=-1,e=1,n=1,s=-1,r=.1,o=2e3){super(),this.isOrthographicCamera=!0,this.type="OrthographicCamera",this.zoom=1,this.view=null,this.left=t,this.right=e,this.top=n,this.bottom=s,this.near=r,this.far=o,this.updateProjectionMatrix()}copy(t,e){return super.copy(t,e),this.left=t.left,this.right=t.right,this.top=t.top,this.bottom=t.bottom,this.near=t.near,this.far=t.far,this.zoom=t.zoom,this.view=t.view===null?null:Object.assign({},t.view),this}setViewOffset(t,e,n,s,r,o){this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=t,this.view.fullHeight=e,this.view.offsetX=n,this.view.offsetY=s,this.view.width=r,this.view.height=o,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){const t=(this.right-this.left)/(2*this.zoom),e=(this.top-this.bottom)/(2*this.zoom),n=(this.right+this.left)/2,s=(this.top+this.bottom)/2;let r=n-t,o=n+t,a=s+e,l=s-e;if(this.view!==null&&this.view.enabled){const c=(this.right-this.left)/this.view.fullWidth/this.zoom,h=(this.top-this.bottom)/this.view.fullHeight/this.zoom;r+=c*this.view.offsetX,o=r+c*this.view.width,a-=h*this.view.offsetY,l=a-h*this.view.height}this.projectionMatrix.makeOrthographic(r,o,a,l,this.near,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(t){const e=super.toJSON(t);return e.object.zoom=this.zoom,e.object.left=this.left,e.object.right=this.right,e.object.top=this.top,e.object.bottom=this.bottom,e.object.near=this.near,e.object.far=this.far,this.view!==null&&(e.object.view=Object.assign({},this.view)),e}}class f1 extends Dh{constructor(){super(new sl(-5,5,5,-5,.5,500)),this.isDirectionalLightShadow=!0}}class d1 extends il{constructor(t,e){super(t,e),this.isDirectionalLight=!0,this.type="DirectionalLight",this.position.copy(Ne.DEFAULT_UP),this.updateMatrix(),this.target=new Ne,this.shadow=new f1}dispose(){super.dispose(),this.shadow.dispose()}copy(t){return super.copy(t),this.target=t.target.clone(),this.shadow=t.shadow.clone(),this}toJSON(t){const e=super.toJSON(t);return e.object.shadow=this.shadow.toJSON(),e.object.target=this.target.uuid,e}}const ys=-90,Ss=1;class p1 extends Ne{constructor(t,e,n){super(),this.type="CubeCamera",this.renderTarget=n,this.coordinateSystem=null,this.activeMipmapLevel=0;const s=new Rn(ys,Ss,t,e);s.layers=this.layers,this.add(s);const r=new Rn(ys,Ss,t,e);r.layers=this.layers,this.add(r);const o=new Rn(ys,Ss,t,e);o.layers=this.layers,this.add(o);const a=new Rn(ys,Ss,t,e);a.layers=this.layers,this.add(a);const l=new Rn(ys,Ss,t,e);l.layers=this.layers,this.add(l);const c=new Rn(ys,Ss,t,e);c.layers=this.layers,this.add(c)}updateCoordinateSystem(){const t=this.coordinateSystem,e=this.children.concat(),[n,s,r,o,a,l]=e;for(const c of e)this.remove(c);if(t===$n)n.up.set(0,1,0),n.lookAt(1,0,0),s.up.set(0,1,0),s.lookAt(-1,0,0),r.up.set(0,0,-1),r.lookAt(0,1,0),o.up.set(0,0,1),o.lookAt(0,-1,0),a.up.set(0,1,0),a.lookAt(0,0,1),l.up.set(0,1,0),l.lookAt(0,0,-1);else if(t===wr)n.up.set(0,-1,0),n.lookAt(-1,0,0),s.up.set(0,-1,0),s.lookAt(1,0,0),r.up.set(0,0,1),r.lookAt(0,1,0),o.up.set(0,0,-1),o.lookAt(0,-1,0),a.up.set(0,-1,0),a.lookAt(0,0,1),l.up.set(0,-1,0),l.lookAt(0,0,-1);else throw new Error("THREE.CubeCamera.updateCoordinateSystem(): Invalid coordinate system: "+t);for(const c of e)this.add(c),c.updateMatrixWorld()}update(t,e){this.parent===null&&this.updateMatrixWorld();const{renderTarget:n,activeMipmapLevel:s}=this;this.coordinateSystem!==t.coordinateSystem&&(this.coordinateSystem=t.coordinateSystem,this.updateCoordinateSystem());const[r,o,a,l,c,h]=this.children,f=t.getRenderTarget(),u=t.getActiveCubeFace(),d=t.getActiveMipmapLevel(),g=t.xr.enabled;t.xr.enabled=!1;const x=n.texture.generateMipmaps;n.texture.generateMipmaps=!1;let p=!1;t.isWebGLRenderer===!0?p=t.state.buffers.depth.getReversed():p=t.reversedDepthBuffer,t.setRenderTarget(n,0,s),p&&t.autoClear===!1&&t.clearDepth(),t.render(e,r),t.setRenderTarget(n,1,s),p&&t.autoClear===!1&&t.clearDepth(),t.render(e,o),t.setRenderTarget(n,2,s),p&&t.autoClear===!1&&t.clearDepth(),t.render(e,a),t.setRenderTarget(n,3,s),p&&t.autoClear===!1&&t.clearDepth(),t.render(e,l),t.setRenderTarget(n,4,s),p&&t.autoClear===!1&&t.clearDepth(),t.render(e,c),n.texture.generateMipmaps=x,t.setRenderTarget(n,5,s),p&&t.autoClear===!1&&t.clearDepth(),t.render(e,h),t.setRenderTarget(f,u,d),t.xr.enabled=g,n.texture.needsPMREMUpdate=!0}}class m1 extends Rn{constructor(t=[]){super(),this.isArrayCamera=!0,this.isMultiViewCamera=!1,this.cameras=t}}class tc{constructor(t=1,e=0,n=0){this.radius=t,this.phi=e,this.theta=n}set(t,e,n){return this.radius=t,this.phi=e,this.theta=n,this}copy(t){return this.radius=t.radius,this.phi=t.phi,this.theta=t.theta,this}makeSafe(){return this.phi=me(this.phi,1e-6,Math.PI-1e-6),this}setFromVector3(t){return this.setFromCartesianCoords(t.x,t.y,t.z)}setFromCartesianCoords(t,e,n){return this.radius=Math.sqrt(t*t+e*e+n*n),this.radius===0?(this.theta=0,this.phi=0):(this.theta=Math.atan2(t,n),this.phi=Math.acos(me(e/this.radius,-1,1))),this}clone(){return new this.constructor().copy(this)}}class g1 extends es{constructor(t,e=null){super(),this.object=t,this.domElement=e,this.enabled=!0,this.state=-1,this.keys={},this.mouseButtons={LEFT:null,MIDDLE:null,RIGHT:null},this.touches={ONE:null,TWO:null}}connect(t){if(t===void 0){le("Controls: connect() now requires an element.");return}this.domElement!==null&&this.disconnect(),this.domElement=t}disconnect(){}dispose(){}update(){}}function ec(i,t,e,n){const s=x1(n);switch(e){case ah:return i*t;case ko:return i*t/s.components*s.byteLength;case W0:return i*t/s.components*s.byteLength;case Os:return i*t*2/s.components*s.byteLength;case X0:return i*t*2/s.components*s.byteLength;case lh:return i*t*3/s.components*s.byteLength;case bn:return i*t*4/s.components*s.byteLength;case q0:return i*t*4/s.components*s.byteLength;case go:case xo:return Math.floor((i+3)/4)*Math.floor((t+3)/4)*8;case _o:case vo:return Math.floor((i+3)/4)*Math.floor((t+3)/4)*16;case Ka:case $a:return Math.max(i,16)*Math.max(t,8)/4;case Za:case Ja:return Math.max(i,8)*Math.max(t,8)/2;case Qa:case t0:case n0:case i0:return Math.floor((i+3)/4)*Math.floor((t+3)/4)*8;case e0:case s0:case r0:return Math.floor((i+3)/4)*Math.floor((t+3)/4)*16;case o0:return Math.floor((i+3)/4)*Math.floor((t+3)/4)*16;case a0:return Math.floor((i+4)/5)*Math.floor((t+3)/4)*16;case l0:return Math.floor((i+4)/5)*Math.floor((t+4)/5)*16;case c0:return Math.floor((i+5)/6)*Math.floor((t+4)/5)*16;case h0:return Math.floor((i+5)/6)*Math.floor((t+5)/6)*16;case u0:return Math.floor((i+7)/8)*Math.floor((t+4)/5)*16;case f0:return Math.floor((i+7)/8)*Math.floor((t+5)/6)*16;case d0:return Math.floor((i+7)/8)*Math.floor((t+7)/8)*16;case p0:return Math.floor((i+9)/10)*Math.floor((t+4)/5)*16;case m0:return Math.floor((i+9)/10)*Math.floor((t+5)/6)*16;case g0:return Math.floor((i+9)/10)*Math.floor((t+7)/8)*16;case x0:return Math.floor((i+9)/10)*Math.floor((t+9)/10)*16;case _0:return Math.floor((i+11)/12)*Math.floor((t+9)/10)*16;case v0:return Math.floor((i+11)/12)*Math.floor((t+11)/12)*16;case M0:case y0:case S0:return Math.ceil(i/4)*Math.ceil(t/4)*16;case b0:case w0:return Math.ceil(i/4)*Math.ceil(t/4)*8;case E0:case T0:return Math.ceil(i/4)*Math.ceil(t/4)*16}throw new Error(`Unable to determine texture byte length for ${e} format.`)}function x1(i){switch(i){case Dn:case ih:return{byteLength:1,components:1};case Sr:case sh:case vi:return{byteLength:2,components:1};case G0:case H0:return{byteLength:2,components:4};case ei:case V0:case Xn:return{byteLength:4,components:1};case rh:case oh:return{byteLength:4,components:3}}throw new Error(`Unknown texture type ${i}.`)}typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("register",{detail:{revision:B0}}));typeof window<"u"&&(window.__THREE__?le("WARNING: Multiple instances of Three.js being imported."):window.__THREE__=B0);function Ih(){let i=null,t=!1,e=null,n=null;function s(r,o){e(r,o),n=i.requestAnimationFrame(s)}return{start:function(){t!==!0&&e!==null&&(n=i.requestAnimationFrame(s),t=!0)},stop:function(){i.cancelAnimationFrame(n),t=!1},setAnimationLoop:function(r){e=r},setContext:function(r){i=r}}}function _1(i){const t=new WeakMap;function e(a,l){const c=a.array,h=a.usage,f=c.byteLength,u=i.createBuffer();i.bindBuffer(l,u),i.bufferData(l,c,h),a.onUploadCallback();let d;if(c instanceof Float32Array)d=i.FLOAT;else if(typeof Float16Array<"u"&&c instanceof Float16Array)d=i.HALF_FLOAT;else if(c instanceof Uint16Array)a.isFloat16BufferAttribute?d=i.HALF_FLOAT:d=i.UNSIGNED_SHORT;else if(c instanceof Int16Array)d=i.SHORT;else if(c instanceof Uint32Array)d=i.UNSIGNED_INT;else if(c instanceof Int32Array)d=i.INT;else if(c instanceof Int8Array)d=i.BYTE;else if(c instanceof Uint8Array)d=i.UNSIGNED_BYTE;else if(c instanceof Uint8ClampedArray)d=i.UNSIGNED_BYTE;else throw new Error("THREE.WebGLAttributes: Unsupported buffer data format: "+c);return{buffer:u,type:d,bytesPerElement:c.BYTES_PER_ELEMENT,version:a.version,size:f}}function n(a,l,c){const h=l.array,f=l.updateRanges;if(i.bindBuffer(c,a),f.length===0)i.bufferSubData(c,0,h);else{f.sort((d,g)=>d.start-g.start);let u=0;for(let d=1;d<f.length;d++){const g=f[u],x=f[d];x.start<=g.start+g.count+1?g.count=Math.max(g.count,x.start+x.count-g.start):(++u,f[u]=x)}f.length=u+1;for(let d=0,g=f.length;d<g;d++){const x=f[d];i.bufferSubData(c,x.start*h.BYTES_PER_ELEMENT,h,x.start,x.count)}l.clearUpdateRanges()}l.onUploadCallback()}function s(a){return a.isInterleavedBufferAttribute&&(a=a.data),t.get(a)}function r(a){a.isInterleavedBufferAttribute&&(a=a.data);const l=t.get(a);l&&(i.deleteBuffer(l.buffer),t.delete(a))}function o(a,l){if(a.isInterleavedBufferAttribute&&(a=a.data),a.isGLBufferAttribute){const h=t.get(a);(!h||h.version<a.version)&&t.set(a,{buffer:a.buffer,type:a.type,bytesPerElement:a.elementSize,version:a.version});return}const c=t.get(a);if(c===void 0)t.set(a,e(a,l));else if(c.version<a.version){if(c.size!==a.array.byteLength)throw new Error("THREE.WebGLAttributes: The size of the buffer attribute's array buffer does not match the original size. Resizing buffer attributes is not supported.");n(c.buffer,a,l),c.version=a.version}}return{get:s,remove:r,update:o}}var v1=`#ifdef USE_ALPHAHASH
	if ( diffuseColor.a < getAlphaHashThreshold( vPosition ) ) discard;
#endif`,M1=`#ifdef USE_ALPHAHASH
	const float ALPHA_HASH_SCALE = 0.05;
	float hash2D( vec2 value ) {
		return fract( 1.0e4 * sin( 17.0 * value.x + 0.1 * value.y ) * ( 0.1 + abs( sin( 13.0 * value.y + value.x ) ) ) );
	}
	float hash3D( vec3 value ) {
		return hash2D( vec2( hash2D( value.xy ), value.z ) );
	}
	float getAlphaHashThreshold( vec3 position ) {
		float maxDeriv = max(
			length( dFdx( position.xyz ) ),
			length( dFdy( position.xyz ) )
		);
		float pixScale = 1.0 / ( ALPHA_HASH_SCALE * maxDeriv );
		vec2 pixScales = vec2(
			exp2( floor( log2( pixScale ) ) ),
			exp2( ceil( log2( pixScale ) ) )
		);
		vec2 alpha = vec2(
			hash3D( floor( pixScales.x * position.xyz ) ),
			hash3D( floor( pixScales.y * position.xyz ) )
		);
		float lerpFactor = fract( log2( pixScale ) );
		float x = ( 1.0 - lerpFactor ) * alpha.x + lerpFactor * alpha.y;
		float a = min( lerpFactor, 1.0 - lerpFactor );
		vec3 cases = vec3(
			x * x / ( 2.0 * a * ( 1.0 - a ) ),
			( x - 0.5 * a ) / ( 1.0 - a ),
			1.0 - ( ( 1.0 - x ) * ( 1.0 - x ) / ( 2.0 * a * ( 1.0 - a ) ) )
		);
		float threshold = ( x < ( 1.0 - a ) )
			? ( ( x < a ) ? cases.x : cases.y )
			: cases.z;
		return clamp( threshold , 1.0e-6, 1.0 );
	}
#endif`,y1=`#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, vAlphaMapUv ).g;
#endif`,S1=`#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,b1=`#ifdef USE_ALPHATEST
	#ifdef ALPHA_TO_COVERAGE
	diffuseColor.a = smoothstep( alphaTest, alphaTest + fwidth( diffuseColor.a ), diffuseColor.a );
	if ( diffuseColor.a == 0.0 ) discard;
	#else
	if ( diffuseColor.a < alphaTest ) discard;
	#endif
#endif`,w1=`#ifdef USE_ALPHATEST
	uniform float alphaTest;
#endif`,E1=`#ifdef USE_AOMAP
	float ambientOcclusion = ( texture2D( aoMap, vAoMapUv ).r - 1.0 ) * aoMapIntensity + 1.0;
	reflectedLight.indirectDiffuse *= ambientOcclusion;
	#if defined( USE_CLEARCOAT ) 
		clearcoatSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_SHEEN ) 
		sheenSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD )
		float dotNV = saturate( dot( geometryNormal, geometryViewDir ) );
		reflectedLight.indirectSpecular *= computeSpecularOcclusion( dotNV, ambientOcclusion, material.roughness );
	#endif
#endif`,T1=`#ifdef USE_AOMAP
	uniform sampler2D aoMap;
	uniform float aoMapIntensity;
#endif`,A1=`#ifdef USE_BATCHING
	#if ! defined( GL_ANGLE_multi_draw )
	#define gl_DrawID _gl_DrawID
	uniform int _gl_DrawID;
	#endif
	uniform highp sampler2D batchingTexture;
	uniform highp usampler2D batchingIdTexture;
	mat4 getBatchingMatrix( const in float i ) {
		int size = textureSize( batchingTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( batchingTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( batchingTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( batchingTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( batchingTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
	float getIndirectIndex( const in int i ) {
		int size = textureSize( batchingIdTexture, 0 ).x;
		int x = i % size;
		int y = i / size;
		return float( texelFetch( batchingIdTexture, ivec2( x, y ), 0 ).r );
	}
#endif
#ifdef USE_BATCHING_COLOR
	uniform sampler2D batchingColorTexture;
	vec4 getBatchingColor( const in float i ) {
		int size = textureSize( batchingColorTexture, 0 ).x;
		int j = int( i );
		int x = j % size;
		int y = j / size;
		return texelFetch( batchingColorTexture, ivec2( x, y ), 0 );
	}
#endif`,C1=`#ifdef USE_BATCHING
	mat4 batchingMatrix = getBatchingMatrix( getIndirectIndex( gl_DrawID ) );
#endif`,R1=`vec3 transformed = vec3( position );
#ifdef USE_ALPHAHASH
	vPosition = vec3( position );
#endif`,P1=`vec3 objectNormal = vec3( normal );
#ifdef USE_TANGENT
	vec3 objectTangent = vec3( tangent.xyz );
#endif`,D1=`float G_BlinnPhong_Implicit( ) {
	return 0.25;
}
float D_BlinnPhong( const in float shininess, const in float dotNH ) {
	return RECIPROCAL_PI * ( shininess * 0.5 + 1.0 ) * pow( dotNH, shininess );
}
vec3 BRDF_BlinnPhong( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in vec3 specularColor, const in float shininess ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( specularColor, 1.0, dotVH );
	float G = G_BlinnPhong_Implicit( );
	float D = D_BlinnPhong( shininess, dotNH );
	return F * ( G * D );
} // validated`,L1=`#ifdef USE_IRIDESCENCE
	const mat3 XYZ_TO_REC709 = mat3(
		 3.2404542, -0.9692660,  0.0556434,
		-1.5371385,  1.8760108, -0.2040259,
		-0.4985314,  0.0415560,  1.0572252
	);
	vec3 Fresnel0ToIor( vec3 fresnel0 ) {
		vec3 sqrtF0 = sqrt( fresnel0 );
		return ( vec3( 1.0 ) + sqrtF0 ) / ( vec3( 1.0 ) - sqrtF0 );
	}
	vec3 IorToFresnel0( vec3 transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - vec3( incidentIor ) ) / ( transmittedIor + vec3( incidentIor ) ) );
	}
	float IorToFresnel0( float transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - incidentIor ) / ( transmittedIor + incidentIor ));
	}
	vec3 evalSensitivity( float OPD, vec3 shift ) {
		float phase = 2.0 * PI * OPD * 1.0e-9;
		vec3 val = vec3( 5.4856e-13, 4.4201e-13, 5.2481e-13 );
		vec3 pos = vec3( 1.6810e+06, 1.7953e+06, 2.2084e+06 );
		vec3 var = vec3( 4.3278e+09, 9.3046e+09, 6.6121e+09 );
		vec3 xyz = val * sqrt( 2.0 * PI * var ) * cos( pos * phase + shift ) * exp( - pow2( phase ) * var );
		xyz.x += 9.7470e-14 * sqrt( 2.0 * PI * 4.5282e+09 ) * cos( 2.2399e+06 * phase + shift[ 0 ] ) * exp( - 4.5282e+09 * pow2( phase ) );
		xyz /= 1.0685e-7;
		vec3 rgb = XYZ_TO_REC709 * xyz;
		return rgb;
	}
	vec3 evalIridescence( float outsideIOR, float eta2, float cosTheta1, float thinFilmThickness, vec3 baseF0 ) {
		vec3 I;
		float iridescenceIOR = mix( outsideIOR, eta2, smoothstep( 0.0, 0.03, thinFilmThickness ) );
		float sinTheta2Sq = pow2( outsideIOR / iridescenceIOR ) * ( 1.0 - pow2( cosTheta1 ) );
		float cosTheta2Sq = 1.0 - sinTheta2Sq;
		if ( cosTheta2Sq < 0.0 ) {
			return vec3( 1.0 );
		}
		float cosTheta2 = sqrt( cosTheta2Sq );
		float R0 = IorToFresnel0( iridescenceIOR, outsideIOR );
		float R12 = F_Schlick( R0, 1.0, cosTheta1 );
		float T121 = 1.0 - R12;
		float phi12 = 0.0;
		if ( iridescenceIOR < outsideIOR ) phi12 = PI;
		float phi21 = PI - phi12;
		vec3 baseIOR = Fresnel0ToIor( clamp( baseF0, 0.0, 0.9999 ) );		vec3 R1 = IorToFresnel0( baseIOR, iridescenceIOR );
		vec3 R23 = F_Schlick( R1, 1.0, cosTheta2 );
		vec3 phi23 = vec3( 0.0 );
		if ( baseIOR[ 0 ] < iridescenceIOR ) phi23[ 0 ] = PI;
		if ( baseIOR[ 1 ] < iridescenceIOR ) phi23[ 1 ] = PI;
		if ( baseIOR[ 2 ] < iridescenceIOR ) phi23[ 2 ] = PI;
		float OPD = 2.0 * iridescenceIOR * thinFilmThickness * cosTheta2;
		vec3 phi = vec3( phi21 ) + phi23;
		vec3 R123 = clamp( R12 * R23, 1e-5, 0.9999 );
		vec3 r123 = sqrt( R123 );
		vec3 Rs = pow2( T121 ) * R23 / ( vec3( 1.0 ) - R123 );
		vec3 C0 = R12 + Rs;
		I = C0;
		vec3 Cm = Rs - T121;
		for ( int m = 1; m <= 2; ++ m ) {
			Cm *= r123;
			vec3 Sm = 2.0 * evalSensitivity( float( m ) * OPD, float( m ) * phi );
			I += Cm * Sm;
		}
		return max( I, vec3( 0.0 ) );
	}
#endif`,I1=`#ifdef USE_BUMPMAP
	uniform sampler2D bumpMap;
	uniform float bumpScale;
	vec2 dHdxy_fwd() {
		vec2 dSTdx = dFdx( vBumpMapUv );
		vec2 dSTdy = dFdy( vBumpMapUv );
		float Hll = bumpScale * texture2D( bumpMap, vBumpMapUv ).x;
		float dBx = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdx ).x - Hll;
		float dBy = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdy ).x - Hll;
		return vec2( dBx, dBy );
	}
	vec3 perturbNormalArb( vec3 surf_pos, vec3 surf_norm, vec2 dHdxy, float faceDirection ) {
		vec3 vSigmaX = normalize( dFdx( surf_pos.xyz ) );
		vec3 vSigmaY = normalize( dFdy( surf_pos.xyz ) );
		vec3 vN = surf_norm;
		vec3 R1 = cross( vSigmaY, vN );
		vec3 R2 = cross( vN, vSigmaX );
		float fDet = dot( vSigmaX, R1 ) * faceDirection;
		vec3 vGrad = sign( fDet ) * ( dHdxy.x * R1 + dHdxy.y * R2 );
		return normalize( abs( fDet ) * surf_norm - vGrad );
	}
#endif`,U1=`#if NUM_CLIPPING_PLANES > 0
	vec4 plane;
	#ifdef ALPHA_TO_COVERAGE
		float distanceToPlane, distanceGradient;
		float clipOpacity = 1.0;
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
			distanceGradient = fwidth( distanceToPlane ) / 2.0;
			clipOpacity *= smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			if ( clipOpacity == 0.0 ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			float unionClipOpacity = 1.0;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
				distanceGradient = fwidth( distanceToPlane ) / 2.0;
				unionClipOpacity *= 1.0 - smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			}
			#pragma unroll_loop_end
			clipOpacity *= 1.0 - unionClipOpacity;
		#endif
		diffuseColor.a *= clipOpacity;
		if ( diffuseColor.a == 0.0 ) discard;
	#else
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			if ( dot( vClipPosition, plane.xyz ) > plane.w ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			bool clipped = true;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				clipped = ( dot( vClipPosition, plane.xyz ) > plane.w ) && clipped;
			}
			#pragma unroll_loop_end
			if ( clipped ) discard;
		#endif
	#endif
#endif`,N1=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
	uniform vec4 clippingPlanes[ NUM_CLIPPING_PLANES ];
#endif`,F1=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
#endif`,O1=`#if NUM_CLIPPING_PLANES > 0
	vClipPosition = - mvPosition.xyz;
#endif`,z1=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )
	diffuseColor *= vColor;
#endif`,B1=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#endif`,k1=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	varying vec4 vColor;
#endif`,V1=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	vColor = vec4( 1.0 );
#endif
#ifdef USE_COLOR_ALPHA
	vColor *= color;
#elif defined( USE_COLOR )
	vColor.rgb *= color;
#endif
#ifdef USE_INSTANCING_COLOR
	vColor.rgb *= instanceColor.rgb;
#endif
#ifdef USE_BATCHING_COLOR
	vColor *= getBatchingColor( getIndirectIndex( gl_DrawID ) );
#endif`,G1=`#define PI 3.141592653589793
#define PI2 6.283185307179586
#define PI_HALF 1.5707963267948966
#define RECIPROCAL_PI 0.3183098861837907
#define RECIPROCAL_PI2 0.15915494309189535
#define EPSILON 1e-6
#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
#define whiteComplement( a ) ( 1.0 - saturate( a ) )
float pow2( const in float x ) { return x*x; }
vec3 pow2( const in vec3 x ) { return x*x; }
float pow3( const in float x ) { return x*x*x; }
float pow4( const in float x ) { float x2 = x*x; return x2*x2; }
float max3( const in vec3 v ) { return max( max( v.x, v.y ), v.z ); }
float average( const in vec3 v ) { return dot( v, vec3( 0.3333333 ) ); }
highp float rand( const in vec2 uv ) {
	const highp float a = 12.9898, b = 78.233, c = 43758.5453;
	highp float dt = dot( uv.xy, vec2( a,b ) ), sn = mod( dt, PI );
	return fract( sin( sn ) * c );
}
#ifdef HIGH_PRECISION
	float precisionSafeLength( vec3 v ) { return length( v ); }
#else
	float precisionSafeLength( vec3 v ) {
		float maxComponent = max3( abs( v ) );
		return length( v / maxComponent ) * maxComponent;
	}
#endif
struct IncidentLight {
	vec3 color;
	vec3 direction;
	bool visible;
};
struct ReflectedLight {
	vec3 directDiffuse;
	vec3 directSpecular;
	vec3 indirectDiffuse;
	vec3 indirectSpecular;
};
#ifdef USE_ALPHAHASH
	varying vec3 vPosition;
#endif
vec3 transformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );
}
vec3 inverseTransformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( vec4( dir, 0.0 ) * matrix ).xyz );
}
bool isPerspectiveMatrix( mat4 m ) {
	return m[ 2 ][ 3 ] == - 1.0;
}
vec2 equirectUv( in vec3 dir ) {
	float u = atan( dir.z, dir.x ) * RECIPROCAL_PI2 + 0.5;
	float v = asin( clamp( dir.y, - 1.0, 1.0 ) ) * RECIPROCAL_PI + 0.5;
	return vec2( u, v );
}
vec3 BRDF_Lambert( const in vec3 diffuseColor ) {
	return RECIPROCAL_PI * diffuseColor;
}
vec3 F_Schlick( const in vec3 f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
}
float F_Schlick( const in float f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
} // validated`,H1=`#ifdef ENVMAP_TYPE_CUBE_UV
	#define cubeUV_minMipLevel 4.0
	#define cubeUV_minTileSize 16.0
	float getFace( vec3 direction ) {
		vec3 absDirection = abs( direction );
		float face = - 1.0;
		if ( absDirection.x > absDirection.z ) {
			if ( absDirection.x > absDirection.y )
				face = direction.x > 0.0 ? 0.0 : 3.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		} else {
			if ( absDirection.z > absDirection.y )
				face = direction.z > 0.0 ? 2.0 : 5.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		}
		return face;
	}
	vec2 getUV( vec3 direction, float face ) {
		vec2 uv;
		if ( face == 0.0 ) {
			uv = vec2( direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 1.0 ) {
			uv = vec2( - direction.x, - direction.z ) / abs( direction.y );
		} else if ( face == 2.0 ) {
			uv = vec2( - direction.x, direction.y ) / abs( direction.z );
		} else if ( face == 3.0 ) {
			uv = vec2( - direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 4.0 ) {
			uv = vec2( - direction.x, direction.z ) / abs( direction.y );
		} else {
			uv = vec2( direction.x, direction.y ) / abs( direction.z );
		}
		return 0.5 * ( uv + 1.0 );
	}
	vec3 bilinearCubeUV( sampler2D envMap, vec3 direction, float mipInt ) {
		float face = getFace( direction );
		float filterInt = max( cubeUV_minMipLevel - mipInt, 0.0 );
		mipInt = max( mipInt, cubeUV_minMipLevel );
		float faceSize = exp2( mipInt );
		highp vec2 uv = getUV( direction, face ) * ( faceSize - 2.0 ) + 1.0;
		if ( face > 2.0 ) {
			uv.y += faceSize;
			face -= 3.0;
		}
		uv.x += face * faceSize;
		uv.x += filterInt * 3.0 * cubeUV_minTileSize;
		uv.y += 4.0 * ( exp2( CUBEUV_MAX_MIP ) - faceSize );
		uv.x *= CUBEUV_TEXEL_WIDTH;
		uv.y *= CUBEUV_TEXEL_HEIGHT;
		#ifdef texture2DGradEXT
			return texture2DGradEXT( envMap, uv, vec2( 0.0 ), vec2( 0.0 ) ).rgb;
		#else
			return texture2D( envMap, uv ).rgb;
		#endif
	}
	#define cubeUV_r0 1.0
	#define cubeUV_m0 - 2.0
	#define cubeUV_r1 0.8
	#define cubeUV_m1 - 1.0
	#define cubeUV_r4 0.4
	#define cubeUV_m4 2.0
	#define cubeUV_r5 0.305
	#define cubeUV_m5 3.0
	#define cubeUV_r6 0.21
	#define cubeUV_m6 4.0
	float roughnessToMip( float roughness ) {
		float mip = 0.0;
		if ( roughness >= cubeUV_r1 ) {
			mip = ( cubeUV_r0 - roughness ) * ( cubeUV_m1 - cubeUV_m0 ) / ( cubeUV_r0 - cubeUV_r1 ) + cubeUV_m0;
		} else if ( roughness >= cubeUV_r4 ) {
			mip = ( cubeUV_r1 - roughness ) * ( cubeUV_m4 - cubeUV_m1 ) / ( cubeUV_r1 - cubeUV_r4 ) + cubeUV_m1;
		} else if ( roughness >= cubeUV_r5 ) {
			mip = ( cubeUV_r4 - roughness ) * ( cubeUV_m5 - cubeUV_m4 ) / ( cubeUV_r4 - cubeUV_r5 ) + cubeUV_m4;
		} else if ( roughness >= cubeUV_r6 ) {
			mip = ( cubeUV_r5 - roughness ) * ( cubeUV_m6 - cubeUV_m5 ) / ( cubeUV_r5 - cubeUV_r6 ) + cubeUV_m5;
		} else {
			mip = - 2.0 * log2( 1.16 * roughness );		}
		return mip;
	}
	vec4 textureCubeUV( sampler2D envMap, vec3 sampleDir, float roughness ) {
		float mip = clamp( roughnessToMip( roughness ), cubeUV_m0, CUBEUV_MAX_MIP );
		float mipF = fract( mip );
		float mipInt = floor( mip );
		vec3 color0 = bilinearCubeUV( envMap, sampleDir, mipInt );
		if ( mipF == 0.0 ) {
			return vec4( color0, 1.0 );
		} else {
			vec3 color1 = bilinearCubeUV( envMap, sampleDir, mipInt + 1.0 );
			return vec4( mix( color0, color1, mipF ), 1.0 );
		}
	}
#endif`,W1=`vec3 transformedNormal = objectNormal;
#ifdef USE_TANGENT
	vec3 transformedTangent = objectTangent;
#endif
#ifdef USE_BATCHING
	mat3 bm = mat3( batchingMatrix );
	transformedNormal /= vec3( dot( bm[ 0 ], bm[ 0 ] ), dot( bm[ 1 ], bm[ 1 ] ), dot( bm[ 2 ], bm[ 2 ] ) );
	transformedNormal = bm * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = bm * transformedTangent;
	#endif
#endif
#ifdef USE_INSTANCING
	mat3 im = mat3( instanceMatrix );
	transformedNormal /= vec3( dot( im[ 0 ], im[ 0 ] ), dot( im[ 1 ], im[ 1 ] ), dot( im[ 2 ], im[ 2 ] ) );
	transformedNormal = im * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = im * transformedTangent;
	#endif
#endif
transformedNormal = normalMatrix * transformedNormal;
#ifdef FLIP_SIDED
	transformedNormal = - transformedNormal;
#endif
#ifdef USE_TANGENT
	transformedTangent = ( modelViewMatrix * vec4( transformedTangent, 0.0 ) ).xyz;
	#ifdef FLIP_SIDED
		transformedTangent = - transformedTangent;
	#endif
#endif`,X1=`#ifdef USE_DISPLACEMENTMAP
	uniform sampler2D displacementMap;
	uniform float displacementScale;
	uniform float displacementBias;
#endif`,q1=`#ifdef USE_DISPLACEMENTMAP
	transformed += normalize( objectNormal ) * ( texture2D( displacementMap, vDisplacementMapUv ).x * displacementScale + displacementBias );
#endif`,Y1=`#ifdef USE_EMISSIVEMAP
	vec4 emissiveColor = texture2D( emissiveMap, vEmissiveMapUv );
	#ifdef DECODE_VIDEO_TEXTURE_EMISSIVE
		emissiveColor = sRGBTransferEOTF( emissiveColor );
	#endif
	totalEmissiveRadiance *= emissiveColor.rgb;
#endif`,j1=`#ifdef USE_EMISSIVEMAP
	uniform sampler2D emissiveMap;
#endif`,Z1="gl_FragColor = linearToOutputTexel( gl_FragColor );",K1=`vec4 LinearTransferOETF( in vec4 value ) {
	return value;
}
vec4 sRGBTransferEOTF( in vec4 value ) {
	return vec4( mix( pow( value.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), value.rgb * 0.0773993808, vec3( lessThanEqual( value.rgb, vec3( 0.04045 ) ) ) ), value.a );
}
vec4 sRGBTransferOETF( in vec4 value ) {
	return vec4( mix( pow( value.rgb, vec3( 0.41666 ) ) * 1.055 - vec3( 0.055 ), value.rgb * 12.92, vec3( lessThanEqual( value.rgb, vec3( 0.0031308 ) ) ) ), value.a );
}`,J1=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vec3 cameraToFrag;
		if ( isOrthographic ) {
			cameraToFrag = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToFrag = normalize( vWorldPosition - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vec3 reflectVec = reflect( cameraToFrag, worldNormal );
		#else
			vec3 reflectVec = refract( cameraToFrag, worldNormal, refractionRatio );
		#endif
	#else
		vec3 reflectVec = vReflect;
	#endif
	#ifdef ENVMAP_TYPE_CUBE
		vec4 envColor = textureCube( envMap, envMapRotation * vec3( flipEnvMap * reflectVec.x, reflectVec.yz ) );
		#ifdef ENVMAP_BLENDING_MULTIPLY
			outgoingLight = mix( outgoingLight, outgoingLight * envColor.xyz, specularStrength * reflectivity );
		#elif defined( ENVMAP_BLENDING_MIX )
			outgoingLight = mix( outgoingLight, envColor.xyz, specularStrength * reflectivity );
		#elif defined( ENVMAP_BLENDING_ADD )
			outgoingLight += envColor.xyz * specularStrength * reflectivity;
		#endif
	#endif
#endif`,$1=`#ifdef USE_ENVMAP
	uniform float envMapIntensity;
	uniform float flipEnvMap;
	uniform mat3 envMapRotation;
	#ifdef ENVMAP_TYPE_CUBE
		uniform samplerCube envMap;
	#else
		uniform sampler2D envMap;
	#endif
#endif`,Q1=`#ifdef USE_ENVMAP
	uniform float reflectivity;
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		varying vec3 vWorldPosition;
		uniform float refractionRatio;
	#else
		varying vec3 vReflect;
	#endif
#endif`,td=`#ifdef USE_ENVMAP
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		
		varying vec3 vWorldPosition;
	#else
		varying vec3 vReflect;
		uniform float refractionRatio;
	#endif
#endif`,ed=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vWorldPosition = worldPosition.xyz;
	#else
		vec3 cameraToVertex;
		if ( isOrthographic ) {
			cameraToVertex = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToVertex = normalize( worldPosition.xyz - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vReflect = reflect( cameraToVertex, worldNormal );
		#else
			vReflect = refract( cameraToVertex, worldNormal, refractionRatio );
		#endif
	#endif
#endif`,nd=`#ifdef USE_FOG
	vFogDepth = - mvPosition.z;
#endif`,id=`#ifdef USE_FOG
	varying float vFogDepth;
#endif`,sd=`#ifdef USE_FOG
	#ifdef FOG_EXP2
		float fogFactor = 1.0 - exp( - fogDensity * fogDensity * vFogDepth * vFogDepth );
	#else
		float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );
	#endif
	gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );
#endif`,rd=`#ifdef USE_FOG
	uniform vec3 fogColor;
	varying float vFogDepth;
	#ifdef FOG_EXP2
		uniform float fogDensity;
	#else
		uniform float fogNear;
		uniform float fogFar;
	#endif
#endif`,od=`#ifdef USE_GRADIENTMAP
	uniform sampler2D gradientMap;
#endif
vec3 getGradientIrradiance( vec3 normal, vec3 lightDirection ) {
	float dotNL = dot( normal, lightDirection );
	vec2 coord = vec2( dotNL * 0.5 + 0.5, 0.0 );
	#ifdef USE_GRADIENTMAP
		return vec3( texture2D( gradientMap, coord ).r );
	#else
		vec2 fw = fwidth( coord ) * 0.5;
		return mix( vec3( 0.7 ), vec3( 1.0 ), smoothstep( 0.7 - fw.x, 0.7 + fw.x, coord.x ) );
	#endif
}`,ad=`#ifdef USE_LIGHTMAP
	uniform sampler2D lightMap;
	uniform float lightMapIntensity;
#endif`,ld=`LambertMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularStrength = specularStrength;`,cd=`varying vec3 vViewPosition;
struct LambertMaterial {
	vec3 diffuseColor;
	float specularStrength;
};
void RE_Direct_Lambert( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Lambert( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Lambert
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Lambert`,hd=`uniform bool receiveShadow;
uniform vec3 ambientLightColor;
#if defined( USE_LIGHT_PROBES )
	uniform vec3 lightProbe[ 9 ];
#endif
vec3 shGetIrradianceAt( in vec3 normal, in vec3 shCoefficients[ 9 ] ) {
	float x = normal.x, y = normal.y, z = normal.z;
	vec3 result = shCoefficients[ 0 ] * 0.886227;
	result += shCoefficients[ 1 ] * 2.0 * 0.511664 * y;
	result += shCoefficients[ 2 ] * 2.0 * 0.511664 * z;
	result += shCoefficients[ 3 ] * 2.0 * 0.511664 * x;
	result += shCoefficients[ 4 ] * 2.0 * 0.429043 * x * y;
	result += shCoefficients[ 5 ] * 2.0 * 0.429043 * y * z;
	result += shCoefficients[ 6 ] * ( 0.743125 * z * z - 0.247708 );
	result += shCoefficients[ 7 ] * 2.0 * 0.429043 * x * z;
	result += shCoefficients[ 8 ] * 0.429043 * ( x * x - y * y );
	return result;
}
vec3 getLightProbeIrradiance( const in vec3 lightProbe[ 9 ], const in vec3 normal ) {
	vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
	vec3 irradiance = shGetIrradianceAt( worldNormal, lightProbe );
	return irradiance;
}
vec3 getAmbientLightIrradiance( const in vec3 ambientLightColor ) {
	vec3 irradiance = ambientLightColor;
	return irradiance;
}
float getDistanceAttenuation( const in float lightDistance, const in float cutoffDistance, const in float decayExponent ) {
	float distanceFalloff = 1.0 / max( pow( lightDistance, decayExponent ), 0.01 );
	if ( cutoffDistance > 0.0 ) {
		distanceFalloff *= pow2( saturate( 1.0 - pow4( lightDistance / cutoffDistance ) ) );
	}
	return distanceFalloff;
}
float getSpotAttenuation( const in float coneCosine, const in float penumbraCosine, const in float angleCosine ) {
	return smoothstep( coneCosine, penumbraCosine, angleCosine );
}
#if NUM_DIR_LIGHTS > 0
	struct DirectionalLight {
		vec3 direction;
		vec3 color;
	};
	uniform DirectionalLight directionalLights[ NUM_DIR_LIGHTS ];
	void getDirectionalLightInfo( const in DirectionalLight directionalLight, out IncidentLight light ) {
		light.color = directionalLight.color;
		light.direction = directionalLight.direction;
		light.visible = true;
	}
#endif
#if NUM_POINT_LIGHTS > 0
	struct PointLight {
		vec3 position;
		vec3 color;
		float distance;
		float decay;
	};
	uniform PointLight pointLights[ NUM_POINT_LIGHTS ];
	void getPointLightInfo( const in PointLight pointLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = pointLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float lightDistance = length( lVector );
		light.color = pointLight.color;
		light.color *= getDistanceAttenuation( lightDistance, pointLight.distance, pointLight.decay );
		light.visible = ( light.color != vec3( 0.0 ) );
	}
#endif
#if NUM_SPOT_LIGHTS > 0
	struct SpotLight {
		vec3 position;
		vec3 direction;
		vec3 color;
		float distance;
		float decay;
		float coneCos;
		float penumbraCos;
	};
	uniform SpotLight spotLights[ NUM_SPOT_LIGHTS ];
	void getSpotLightInfo( const in SpotLight spotLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = spotLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float angleCos = dot( light.direction, spotLight.direction );
		float spotAttenuation = getSpotAttenuation( spotLight.coneCos, spotLight.penumbraCos, angleCos );
		if ( spotAttenuation > 0.0 ) {
			float lightDistance = length( lVector );
			light.color = spotLight.color * spotAttenuation;
			light.color *= getDistanceAttenuation( lightDistance, spotLight.distance, spotLight.decay );
			light.visible = ( light.color != vec3( 0.0 ) );
		} else {
			light.color = vec3( 0.0 );
			light.visible = false;
		}
	}
#endif
#if NUM_RECT_AREA_LIGHTS > 0
	struct RectAreaLight {
		vec3 color;
		vec3 position;
		vec3 halfWidth;
		vec3 halfHeight;
	};
	uniform sampler2D ltc_1;	uniform sampler2D ltc_2;
	uniform RectAreaLight rectAreaLights[ NUM_RECT_AREA_LIGHTS ];
#endif
#if NUM_HEMI_LIGHTS > 0
	struct HemisphereLight {
		vec3 direction;
		vec3 skyColor;
		vec3 groundColor;
	};
	uniform HemisphereLight hemisphereLights[ NUM_HEMI_LIGHTS ];
	vec3 getHemisphereLightIrradiance( const in HemisphereLight hemiLight, const in vec3 normal ) {
		float dotNL = dot( normal, hemiLight.direction );
		float hemiDiffuseWeight = 0.5 * dotNL + 0.5;
		vec3 irradiance = mix( hemiLight.groundColor, hemiLight.skyColor, hemiDiffuseWeight );
		return irradiance;
	}
#endif`,ud=`#ifdef USE_ENVMAP
	vec3 getIBLIrradiance( const in vec3 normal ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * worldNormal, 1.0 );
			return PI * envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	vec3 getIBLRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 reflectVec = reflect( - viewDir, normal );
			reflectVec = normalize( mix( reflectVec, normal, pow4( roughness ) ) );
			reflectVec = inverseTransformDirection( reflectVec, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );
			return envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	#ifdef USE_ANISOTROPY
		vec3 getIBLAnisotropyRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
			#ifdef ENVMAP_TYPE_CUBE_UV
				vec3 bentNormal = cross( bitangent, viewDir );
				bentNormal = normalize( cross( bentNormal, bitangent ) );
				bentNormal = normalize( mix( bentNormal, normal, pow2( pow2( 1.0 - anisotropy * ( 1.0 - roughness ) ) ) ) );
				return getIBLRadiance( viewDir, bentNormal, roughness );
			#else
				return vec3( 0.0 );
			#endif
		}
	#endif
#endif`,fd=`ToonMaterial material;
material.diffuseColor = diffuseColor.rgb;`,dd=`varying vec3 vViewPosition;
struct ToonMaterial {
	vec3 diffuseColor;
};
void RE_Direct_Toon( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 irradiance = getGradientIrradiance( geometryNormal, directLight.direction ) * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Toon( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Toon
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Toon`,pd=`BlinnPhongMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularColor = specular;
material.specularShininess = shininess;
material.specularStrength = specularStrength;`,md=`varying vec3 vViewPosition;
struct BlinnPhongMaterial {
	vec3 diffuseColor;
	vec3 specularColor;
	float specularShininess;
	float specularStrength;
};
void RE_Direct_BlinnPhong( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
	reflectedLight.directSpecular += irradiance * BRDF_BlinnPhong( directLight.direction, geometryViewDir, geometryNormal, material.specularColor, material.specularShininess ) * material.specularStrength;
}
void RE_IndirectDiffuse_BlinnPhong( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_BlinnPhong
#define RE_IndirectDiffuse		RE_IndirectDiffuse_BlinnPhong`,gd=`PhysicalMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.diffuseContribution = diffuseColor.rgb * ( 1.0 - metalnessFactor );
material.metalness = metalnessFactor;
vec3 dxy = max( abs( dFdx( nonPerturbedNormal ) ), abs( dFdy( nonPerturbedNormal ) ) );
float geometryRoughness = max( max( dxy.x, dxy.y ), dxy.z );
material.roughness = max( roughnessFactor, 0.0525 );material.roughness += geometryRoughness;
material.roughness = min( material.roughness, 1.0 );
#ifdef IOR
	material.ior = ior;
	#ifdef USE_SPECULAR
		float specularIntensityFactor = specularIntensity;
		vec3 specularColorFactor = specularColor;
		#ifdef USE_SPECULAR_COLORMAP
			specularColorFactor *= texture2D( specularColorMap, vSpecularColorMapUv ).rgb;
		#endif
		#ifdef USE_SPECULAR_INTENSITYMAP
			specularIntensityFactor *= texture2D( specularIntensityMap, vSpecularIntensityMapUv ).a;
		#endif
		material.specularF90 = mix( specularIntensityFactor, 1.0, metalnessFactor );
	#else
		float specularIntensityFactor = 1.0;
		vec3 specularColorFactor = vec3( 1.0 );
		material.specularF90 = 1.0;
	#endif
	material.specularColor = min( pow2( ( material.ior - 1.0 ) / ( material.ior + 1.0 ) ) * specularColorFactor, vec3( 1.0 ) ) * specularIntensityFactor;
	material.specularColorBlended = mix( material.specularColor, diffuseColor.rgb, metalnessFactor );
#else
	material.specularColor = vec3( 0.04 );
	material.specularColorBlended = mix( material.specularColor, diffuseColor.rgb, metalnessFactor );
	material.specularF90 = 1.0;
#endif
#ifdef USE_CLEARCOAT
	material.clearcoat = clearcoat;
	material.clearcoatRoughness = clearcoatRoughness;
	material.clearcoatF0 = vec3( 0.04 );
	material.clearcoatF90 = 1.0;
	#ifdef USE_CLEARCOATMAP
		material.clearcoat *= texture2D( clearcoatMap, vClearcoatMapUv ).x;
	#endif
	#ifdef USE_CLEARCOAT_ROUGHNESSMAP
		material.clearcoatRoughness *= texture2D( clearcoatRoughnessMap, vClearcoatRoughnessMapUv ).y;
	#endif
	material.clearcoat = saturate( material.clearcoat );	material.clearcoatRoughness = max( material.clearcoatRoughness, 0.0525 );
	material.clearcoatRoughness += geometryRoughness;
	material.clearcoatRoughness = min( material.clearcoatRoughness, 1.0 );
#endif
#ifdef USE_DISPERSION
	material.dispersion = dispersion;
#endif
#ifdef USE_IRIDESCENCE
	material.iridescence = iridescence;
	material.iridescenceIOR = iridescenceIOR;
	#ifdef USE_IRIDESCENCEMAP
		material.iridescence *= texture2D( iridescenceMap, vIridescenceMapUv ).r;
	#endif
	#ifdef USE_IRIDESCENCE_THICKNESSMAP
		material.iridescenceThickness = (iridescenceThicknessMaximum - iridescenceThicknessMinimum) * texture2D( iridescenceThicknessMap, vIridescenceThicknessMapUv ).g + iridescenceThicknessMinimum;
	#else
		material.iridescenceThickness = iridescenceThicknessMaximum;
	#endif
#endif
#ifdef USE_SHEEN
	material.sheenColor = sheenColor;
	#ifdef USE_SHEEN_COLORMAP
		material.sheenColor *= texture2D( sheenColorMap, vSheenColorMapUv ).rgb;
	#endif
	material.sheenRoughness = clamp( sheenRoughness, 0.0001, 1.0 );
	#ifdef USE_SHEEN_ROUGHNESSMAP
		material.sheenRoughness *= texture2D( sheenRoughnessMap, vSheenRoughnessMapUv ).a;
	#endif
#endif
#ifdef USE_ANISOTROPY
	#ifdef USE_ANISOTROPYMAP
		mat2 anisotropyMat = mat2( anisotropyVector.x, anisotropyVector.y, - anisotropyVector.y, anisotropyVector.x );
		vec3 anisotropyPolar = texture2D( anisotropyMap, vAnisotropyMapUv ).rgb;
		vec2 anisotropyV = anisotropyMat * normalize( 2.0 * anisotropyPolar.rg - vec2( 1.0 ) ) * anisotropyPolar.b;
	#else
		vec2 anisotropyV = anisotropyVector;
	#endif
	material.anisotropy = length( anisotropyV );
	if( material.anisotropy == 0.0 ) {
		anisotropyV = vec2( 1.0, 0.0 );
	} else {
		anisotropyV /= material.anisotropy;
		material.anisotropy = saturate( material.anisotropy );
	}
	material.alphaT = mix( pow2( material.roughness ), 1.0, pow2( material.anisotropy ) );
	material.anisotropyT = tbn[ 0 ] * anisotropyV.x + tbn[ 1 ] * anisotropyV.y;
	material.anisotropyB = tbn[ 1 ] * anisotropyV.x - tbn[ 0 ] * anisotropyV.y;
#endif`,xd=`uniform sampler2D dfgLUT;
struct PhysicalMaterial {
	vec3 diffuseColor;
	vec3 diffuseContribution;
	vec3 specularColor;
	vec3 specularColorBlended;
	float roughness;
	float metalness;
	float specularF90;
	float dispersion;
	#ifdef USE_CLEARCOAT
		float clearcoat;
		float clearcoatRoughness;
		vec3 clearcoatF0;
		float clearcoatF90;
	#endif
	#ifdef USE_IRIDESCENCE
		float iridescence;
		float iridescenceIOR;
		float iridescenceThickness;
		vec3 iridescenceFresnel;
		vec3 iridescenceF0;
		vec3 iridescenceFresnelDielectric;
		vec3 iridescenceFresnelMetallic;
	#endif
	#ifdef USE_SHEEN
		vec3 sheenColor;
		float sheenRoughness;
	#endif
	#ifdef IOR
		float ior;
	#endif
	#ifdef USE_TRANSMISSION
		float transmission;
		float transmissionAlpha;
		float thickness;
		float attenuationDistance;
		vec3 attenuationColor;
	#endif
	#ifdef USE_ANISOTROPY
		float anisotropy;
		float alphaT;
		vec3 anisotropyT;
		vec3 anisotropyB;
	#endif
};
vec3 clearcoatSpecularDirect = vec3( 0.0 );
vec3 clearcoatSpecularIndirect = vec3( 0.0 );
vec3 sheenSpecularDirect = vec3( 0.0 );
vec3 sheenSpecularIndirect = vec3(0.0 );
vec3 Schlick_to_F0( const in vec3 f, const in float f90, const in float dotVH ) {
    float x = clamp( 1.0 - dotVH, 0.0, 1.0 );
    float x2 = x * x;
    float x5 = clamp( x * x2 * x2, 0.0, 0.9999 );
    return ( f - vec3( f90 ) * x5 ) / ( 1.0 - x5 );
}
float V_GGX_SmithCorrelated( const in float alpha, const in float dotNL, const in float dotNV ) {
	float a2 = pow2( alpha );
	float gv = dotNL * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNV ) );
	float gl = dotNV * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNL ) );
	return 0.5 / max( gv + gl, EPSILON );
}
float D_GGX( const in float alpha, const in float dotNH ) {
	float a2 = pow2( alpha );
	float denom = pow2( dotNH ) * ( a2 - 1.0 ) + 1.0;
	return RECIPROCAL_PI * a2 / pow2( denom );
}
#ifdef USE_ANISOTROPY
	float V_GGX_SmithCorrelated_Anisotropic( const in float alphaT, const in float alphaB, const in float dotTV, const in float dotBV, const in float dotTL, const in float dotBL, const in float dotNV, const in float dotNL ) {
		float gv = dotNL * length( vec3( alphaT * dotTV, alphaB * dotBV, dotNV ) );
		float gl = dotNV * length( vec3( alphaT * dotTL, alphaB * dotBL, dotNL ) );
		float v = 0.5 / ( gv + gl );
		return v;
	}
	float D_GGX_Anisotropic( const in float alphaT, const in float alphaB, const in float dotNH, const in float dotTH, const in float dotBH ) {
		float a2 = alphaT * alphaB;
		highp vec3 v = vec3( alphaB * dotTH, alphaT * dotBH, a2 * dotNH );
		highp float v2 = dot( v, v );
		float w2 = a2 / v2;
		return RECIPROCAL_PI * a2 * pow2 ( w2 );
	}
#endif
#ifdef USE_CLEARCOAT
	vec3 BRDF_GGX_Clearcoat( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material) {
		vec3 f0 = material.clearcoatF0;
		float f90 = material.clearcoatF90;
		float roughness = material.clearcoatRoughness;
		float alpha = pow2( roughness );
		vec3 halfDir = normalize( lightDir + viewDir );
		float dotNL = saturate( dot( normal, lightDir ) );
		float dotNV = saturate( dot( normal, viewDir ) );
		float dotNH = saturate( dot( normal, halfDir ) );
		float dotVH = saturate( dot( viewDir, halfDir ) );
		vec3 F = F_Schlick( f0, f90, dotVH );
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
		return F * ( V * D );
	}
#endif
vec3 BRDF_GGX( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material ) {
	vec3 f0 = material.specularColorBlended;
	float f90 = material.specularF90;
	float roughness = material.roughness;
	float alpha = pow2( roughness );
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( f0, f90, dotVH );
	#ifdef USE_IRIDESCENCE
		F = mix( F, material.iridescenceFresnel, material.iridescence );
	#endif
	#ifdef USE_ANISOTROPY
		float dotTL = dot( material.anisotropyT, lightDir );
		float dotTV = dot( material.anisotropyT, viewDir );
		float dotTH = dot( material.anisotropyT, halfDir );
		float dotBL = dot( material.anisotropyB, lightDir );
		float dotBV = dot( material.anisotropyB, viewDir );
		float dotBH = dot( material.anisotropyB, halfDir );
		float V = V_GGX_SmithCorrelated_Anisotropic( material.alphaT, alpha, dotTV, dotBV, dotTL, dotBL, dotNV, dotNL );
		float D = D_GGX_Anisotropic( material.alphaT, alpha, dotNH, dotTH, dotBH );
	#else
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
	#endif
	return F * ( V * D );
}
vec2 LTC_Uv( const in vec3 N, const in vec3 V, const in float roughness ) {
	const float LUT_SIZE = 64.0;
	const float LUT_SCALE = ( LUT_SIZE - 1.0 ) / LUT_SIZE;
	const float LUT_BIAS = 0.5 / LUT_SIZE;
	float dotNV = saturate( dot( N, V ) );
	vec2 uv = vec2( roughness, sqrt( 1.0 - dotNV ) );
	uv = uv * LUT_SCALE + LUT_BIAS;
	return uv;
}
float LTC_ClippedSphereFormFactor( const in vec3 f ) {
	float l = length( f );
	return max( ( l * l + f.z ) / ( l + 1.0 ), 0.0 );
}
vec3 LTC_EdgeVectorFormFactor( const in vec3 v1, const in vec3 v2 ) {
	float x = dot( v1, v2 );
	float y = abs( x );
	float a = 0.8543985 + ( 0.4965155 + 0.0145206 * y ) * y;
	float b = 3.4175940 + ( 4.1616724 + y ) * y;
	float v = a / b;
	float theta_sintheta = ( x > 0.0 ) ? v : 0.5 * inversesqrt( max( 1.0 - x * x, 1e-7 ) ) - v;
	return cross( v1, v2 ) * theta_sintheta;
}
vec3 LTC_Evaluate( const in vec3 N, const in vec3 V, const in vec3 P, const in mat3 mInv, const in vec3 rectCoords[ 4 ] ) {
	vec3 v1 = rectCoords[ 1 ] - rectCoords[ 0 ];
	vec3 v2 = rectCoords[ 3 ] - rectCoords[ 0 ];
	vec3 lightNormal = cross( v1, v2 );
	if( dot( lightNormal, P - rectCoords[ 0 ] ) < 0.0 ) return vec3( 0.0 );
	vec3 T1, T2;
	T1 = normalize( V - N * dot( V, N ) );
	T2 = - cross( N, T1 );
	mat3 mat = mInv * transpose( mat3( T1, T2, N ) );
	vec3 coords[ 4 ];
	coords[ 0 ] = mat * ( rectCoords[ 0 ] - P );
	coords[ 1 ] = mat * ( rectCoords[ 1 ] - P );
	coords[ 2 ] = mat * ( rectCoords[ 2 ] - P );
	coords[ 3 ] = mat * ( rectCoords[ 3 ] - P );
	coords[ 0 ] = normalize( coords[ 0 ] );
	coords[ 1 ] = normalize( coords[ 1 ] );
	coords[ 2 ] = normalize( coords[ 2 ] );
	coords[ 3 ] = normalize( coords[ 3 ] );
	vec3 vectorFormFactor = vec3( 0.0 );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 0 ], coords[ 1 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 1 ], coords[ 2 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 2 ], coords[ 3 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 3 ], coords[ 0 ] );
	float result = LTC_ClippedSphereFormFactor( vectorFormFactor );
	return vec3( result );
}
#if defined( USE_SHEEN )
float D_Charlie( float roughness, float dotNH ) {
	float alpha = pow2( roughness );
	float invAlpha = 1.0 / alpha;
	float cos2h = dotNH * dotNH;
	float sin2h = max( 1.0 - cos2h, 0.0078125 );
	return ( 2.0 + invAlpha ) * pow( sin2h, invAlpha * 0.5 ) / ( 2.0 * PI );
}
float V_Neubelt( float dotNV, float dotNL ) {
	return saturate( 1.0 / ( 4.0 * ( dotNL + dotNV - dotNL * dotNV ) ) );
}
vec3 BRDF_Sheen( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, vec3 sheenColor, const in float sheenRoughness ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float D = D_Charlie( sheenRoughness, dotNH );
	float V = V_Neubelt( dotNV, dotNL );
	return sheenColor * ( D * V );
}
#endif
float IBLSheenBRDF( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	float r2 = roughness * roughness;
	float rInv = 1.0 / ( roughness + 0.1 );
	float a = -1.9362 + 1.0678 * roughness + 0.4573 * r2 - 0.8469 * rInv;
	float b = -0.6014 + 0.5538 * roughness - 0.4670 * r2 - 0.1255 * rInv;
	float DG = exp( a * dotNV + b );
	return saturate( DG );
}
vec3 EnvironmentBRDF( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	vec2 fab = texture2D( dfgLUT, vec2( roughness, dotNV ) ).rg;
	return specularColor * fab.x + specularF90 * fab.y;
}
#ifdef USE_IRIDESCENCE
void computeMultiscatteringIridescence( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float iridescence, const in vec3 iridescenceF0, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#else
void computeMultiscattering( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#endif
	float dotNV = saturate( dot( normal, viewDir ) );
	vec2 fab = texture2D( dfgLUT, vec2( roughness, dotNV ) ).rg;
	#ifdef USE_IRIDESCENCE
		vec3 Fr = mix( specularColor, iridescenceF0, iridescence );
	#else
		vec3 Fr = specularColor;
	#endif
	vec3 FssEss = Fr * fab.x + specularF90 * fab.y;
	float Ess = fab.x + fab.y;
	float Ems = 1.0 - Ess;
	vec3 Favg = Fr + ( 1.0 - Fr ) * 0.047619;	vec3 Fms = FssEss * Favg / ( 1.0 - Ems * Favg );
	singleScatter += FssEss;
	multiScatter += Fms * Ems;
}
vec3 BRDF_GGX_Multiscatter( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material ) {
	vec3 singleScatter = BRDF_GGX( lightDir, viewDir, normal, material );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	vec2 dfgV = texture2D( dfgLUT, vec2( material.roughness, dotNV ) ).rg;
	vec2 dfgL = texture2D( dfgLUT, vec2( material.roughness, dotNL ) ).rg;
	vec3 FssEss_V = material.specularColorBlended * dfgV.x + material.specularF90 * dfgV.y;
	vec3 FssEss_L = material.specularColorBlended * dfgL.x + material.specularF90 * dfgL.y;
	float Ess_V = dfgV.x + dfgV.y;
	float Ess_L = dfgL.x + dfgL.y;
	float Ems_V = 1.0 - Ess_V;
	float Ems_L = 1.0 - Ess_L;
	vec3 Favg = material.specularColorBlended + ( 1.0 - material.specularColorBlended ) * 0.047619;
	vec3 Fms = FssEss_V * FssEss_L * Favg / ( 1.0 - Ems_V * Ems_L * Favg + EPSILON );
	float compensationFactor = Ems_V * Ems_L;
	vec3 multiScatter = Fms * compensationFactor;
	return singleScatter + multiScatter;
}
#if NUM_RECT_AREA_LIGHTS > 0
	void RE_Direct_RectArea_Physical( const in RectAreaLight rectAreaLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
		vec3 normal = geometryNormal;
		vec3 viewDir = geometryViewDir;
		vec3 position = geometryPosition;
		vec3 lightPos = rectAreaLight.position;
		vec3 halfWidth = rectAreaLight.halfWidth;
		vec3 halfHeight = rectAreaLight.halfHeight;
		vec3 lightColor = rectAreaLight.color;
		float roughness = material.roughness;
		vec3 rectCoords[ 4 ];
		rectCoords[ 0 ] = lightPos + halfWidth - halfHeight;		rectCoords[ 1 ] = lightPos - halfWidth - halfHeight;
		rectCoords[ 2 ] = lightPos - halfWidth + halfHeight;
		rectCoords[ 3 ] = lightPos + halfWidth + halfHeight;
		vec2 uv = LTC_Uv( normal, viewDir, roughness );
		vec4 t1 = texture2D( ltc_1, uv );
		vec4 t2 = texture2D( ltc_2, uv );
		mat3 mInv = mat3(
			vec3( t1.x, 0, t1.y ),
			vec3(    0, 1,    0 ),
			vec3( t1.z, 0, t1.w )
		);
		vec3 fresnel = ( material.specularColorBlended * t2.x + ( material.specularF90 - material.specularColorBlended ) * t2.y );
		reflectedLight.directSpecular += lightColor * fresnel * LTC_Evaluate( normal, viewDir, position, mInv, rectCoords );
		reflectedLight.directDiffuse += lightColor * material.diffuseContribution * LTC_Evaluate( normal, viewDir, position, mat3( 1.0 ), rectCoords );
		#ifdef USE_CLEARCOAT
			vec3 Ncc = geometryClearcoatNormal;
			vec2 uvClearcoat = LTC_Uv( Ncc, viewDir, material.clearcoatRoughness );
			vec4 t1Clearcoat = texture2D( ltc_1, uvClearcoat );
			vec4 t2Clearcoat = texture2D( ltc_2, uvClearcoat );
			mat3 mInvClearcoat = mat3(
				vec3( t1Clearcoat.x, 0, t1Clearcoat.y ),
				vec3(             0, 1,             0 ),
				vec3( t1Clearcoat.z, 0, t1Clearcoat.w )
			);
			vec3 fresnelClearcoat = material.clearcoatF0 * t2Clearcoat.x + ( material.clearcoatF90 - material.clearcoatF0 ) * t2Clearcoat.y;
			clearcoatSpecularDirect += lightColor * fresnelClearcoat * LTC_Evaluate( Ncc, viewDir, position, mInvClearcoat, rectCoords );
		#endif
	}
#endif
void RE_Direct_Physical( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	#ifdef USE_CLEARCOAT
		float dotNLcc = saturate( dot( geometryClearcoatNormal, directLight.direction ) );
		vec3 ccIrradiance = dotNLcc * directLight.color;
		clearcoatSpecularDirect += ccIrradiance * BRDF_GGX_Clearcoat( directLight.direction, geometryViewDir, geometryClearcoatNormal, material );
	#endif
	#ifdef USE_SHEEN
 
 		sheenSpecularDirect += irradiance * BRDF_Sheen( directLight.direction, geometryViewDir, geometryNormal, material.sheenColor, material.sheenRoughness );
 
 		float sheenAlbedoV = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
 		float sheenAlbedoL = IBLSheenBRDF( geometryNormal, directLight.direction, material.sheenRoughness );
 
 		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * max( sheenAlbedoV, sheenAlbedoL );
 
 		irradiance *= sheenEnergyComp;
 
 	#endif
	reflectedLight.directSpecular += irradiance * BRDF_GGX_Multiscatter( directLight.direction, geometryViewDir, geometryNormal, material );
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseContribution );
}
void RE_IndirectDiffuse_Physical( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 diffuse = irradiance * BRDF_Lambert( material.diffuseContribution );
	#ifdef USE_SHEEN
		float sheenAlbedo = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * sheenAlbedo;
		diffuse *= sheenEnergyComp;
	#endif
	reflectedLight.indirectDiffuse += diffuse;
}
void RE_IndirectSpecular_Physical( const in vec3 radiance, const in vec3 irradiance, const in vec3 clearcoatRadiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
	#ifdef USE_CLEARCOAT
		clearcoatSpecularIndirect += clearcoatRadiance * EnvironmentBRDF( geometryClearcoatNormal, geometryViewDir, material.clearcoatF0, material.clearcoatF90, material.clearcoatRoughness );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularIndirect += irradiance * material.sheenColor * IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness ) * RECIPROCAL_PI;
 	#endif
	vec3 singleScatteringDielectric = vec3( 0.0 );
	vec3 multiScatteringDielectric = vec3( 0.0 );
	vec3 singleScatteringMetallic = vec3( 0.0 );
	vec3 multiScatteringMetallic = vec3( 0.0 );
	#ifdef USE_IRIDESCENCE
		computeMultiscatteringIridescence( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.iridescence, material.iridescenceFresnelDielectric, material.roughness, singleScatteringDielectric, multiScatteringDielectric );
		computeMultiscatteringIridescence( geometryNormal, geometryViewDir, material.diffuseColor, material.specularF90, material.iridescence, material.iridescenceFresnelMetallic, material.roughness, singleScatteringMetallic, multiScatteringMetallic );
	#else
		computeMultiscattering( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.roughness, singleScatteringDielectric, multiScatteringDielectric );
		computeMultiscattering( geometryNormal, geometryViewDir, material.diffuseColor, material.specularF90, material.roughness, singleScatteringMetallic, multiScatteringMetallic );
	#endif
	vec3 singleScattering = mix( singleScatteringDielectric, singleScatteringMetallic, material.metalness );
	vec3 multiScattering = mix( multiScatteringDielectric, multiScatteringMetallic, material.metalness );
	vec3 totalScatteringDielectric = singleScatteringDielectric + multiScatteringDielectric;
	vec3 diffuse = material.diffuseContribution * ( 1.0 - totalScatteringDielectric );
	vec3 cosineWeightedIrradiance = irradiance * RECIPROCAL_PI;
	vec3 indirectSpecular = radiance * singleScattering;
	indirectSpecular += multiScattering * cosineWeightedIrradiance;
	vec3 indirectDiffuse = diffuse * cosineWeightedIrradiance;
	#ifdef USE_SHEEN
		float sheenAlbedo = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * sheenAlbedo;
		indirectSpecular *= sheenEnergyComp;
		indirectDiffuse *= sheenEnergyComp;
	#endif
	reflectedLight.indirectSpecular += indirectSpecular;
	reflectedLight.indirectDiffuse += indirectDiffuse;
}
#define RE_Direct				RE_Direct_Physical
#define RE_Direct_RectArea		RE_Direct_RectArea_Physical
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Physical
#define RE_IndirectSpecular		RE_IndirectSpecular_Physical
float computeSpecularOcclusion( const in float dotNV, const in float ambientOcclusion, const in float roughness ) {
	return saturate( pow( dotNV + ambientOcclusion, exp2( - 16.0 * roughness - 1.0 ) ) - 1.0 + ambientOcclusion );
}`,_d=`
vec3 geometryPosition = - vViewPosition;
vec3 geometryNormal = normal;
vec3 geometryViewDir = ( isOrthographic ) ? vec3( 0, 0, 1 ) : normalize( vViewPosition );
vec3 geometryClearcoatNormal = vec3( 0.0 );
#ifdef USE_CLEARCOAT
	geometryClearcoatNormal = clearcoatNormal;
#endif
#ifdef USE_IRIDESCENCE
	float dotNVi = saturate( dot( normal, geometryViewDir ) );
	if ( material.iridescenceThickness == 0.0 ) {
		material.iridescence = 0.0;
	} else {
		material.iridescence = saturate( material.iridescence );
	}
	if ( material.iridescence > 0.0 ) {
		material.iridescenceFresnelDielectric = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.specularColor );
		material.iridescenceFresnelMetallic = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.diffuseColor );
		material.iridescenceFresnel = mix( material.iridescenceFresnelDielectric, material.iridescenceFresnelMetallic, material.metalness );
		material.iridescenceF0 = Schlick_to_F0( material.iridescenceFresnel, 1.0, dotNVi );
	}
#endif
IncidentLight directLight;
#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )
	PointLight pointLight;
	#if defined( USE_SHADOWMAP ) && NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) {
		pointLight = pointLights[ i ];
		getPointLightInfo( pointLight, geometryPosition, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_POINT_LIGHT_SHADOWS ) && ( defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_BASIC ) )
		pointLightShadow = pointLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getPointShadow( pointShadowMap[ i ], pointLightShadow.shadowMapSize, pointLightShadow.shadowIntensity, pointLightShadow.shadowBias, pointLightShadow.shadowRadius, vPointShadowCoord[ i ], pointLightShadow.shadowCameraNear, pointLightShadow.shadowCameraFar ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct )
	SpotLight spotLight;
	vec4 spotColor;
	vec3 spotLightCoord;
	bool inSpotLightMap;
	#if defined( USE_SHADOWMAP ) && NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHTS; i ++ ) {
		spotLight = spotLights[ i ];
		getSpotLightInfo( spotLight, geometryPosition, directLight );
		#if ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#define SPOT_LIGHT_MAP_INDEX UNROLLED_LOOP_INDEX
		#elif ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		#define SPOT_LIGHT_MAP_INDEX NUM_SPOT_LIGHT_MAPS
		#else
		#define SPOT_LIGHT_MAP_INDEX ( UNROLLED_LOOP_INDEX - NUM_SPOT_LIGHT_SHADOWS + NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#endif
		#if ( SPOT_LIGHT_MAP_INDEX < NUM_SPOT_LIGHT_MAPS )
			spotLightCoord = vSpotLightCoord[ i ].xyz / vSpotLightCoord[ i ].w;
			inSpotLightMap = all( lessThan( abs( spotLightCoord * 2. - 1. ), vec3( 1.0 ) ) );
			spotColor = texture2D( spotLightMap[ SPOT_LIGHT_MAP_INDEX ], spotLightCoord.xy );
			directLight.color = inSpotLightMap ? directLight.color * spotColor.rgb : directLight.color;
		#endif
		#undef SPOT_LIGHT_MAP_INDEX
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		spotLightShadow = spotLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( spotShadowMap[ i ], spotLightShadow.shadowMapSize, spotLightShadow.shadowIntensity, spotLightShadow.shadowBias, spotLightShadow.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
	DirectionalLight directionalLight;
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHTS; i ++ ) {
		directionalLight = directionalLights[ i ];
		getDirectionalLightInfo( directionalLight, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_DIR_LIGHT_SHADOWS )
		directionalLightShadow = directionalLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_RECT_AREA_LIGHTS > 0 ) && defined( RE_Direct_RectArea )
	RectAreaLight rectAreaLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_RECT_AREA_LIGHTS; i ++ ) {
		rectAreaLight = rectAreaLights[ i ];
		RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if defined( RE_IndirectDiffuse )
	vec3 iblIrradiance = vec3( 0.0 );
	vec3 irradiance = getAmbientLightIrradiance( ambientLightColor );
	#if defined( USE_LIGHT_PROBES )
		irradiance += getLightProbeIrradiance( lightProbe, geometryNormal );
	#endif
	#if ( NUM_HEMI_LIGHTS > 0 )
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_HEMI_LIGHTS; i ++ ) {
			irradiance += getHemisphereLightIrradiance( hemisphereLights[ i ], geometryNormal );
		}
		#pragma unroll_loop_end
	#endif
#endif
#if defined( RE_IndirectSpecular )
	vec3 radiance = vec3( 0.0 );
	vec3 clearcoatRadiance = vec3( 0.0 );
#endif`,vd=`#if defined( RE_IndirectDiffuse )
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;
		irradiance += lightMapIrradiance;
	#endif
	#if defined( USE_ENVMAP ) && defined( ENVMAP_TYPE_CUBE_UV )
		#if defined( STANDARD ) || defined( LAMBERT ) || defined( PHONG )
			iblIrradiance += getIBLIrradiance( geometryNormal );
		#endif
	#endif
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	#ifdef USE_ANISOTROPY
		radiance += getIBLAnisotropyRadiance( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
	#else
		radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );
	#endif
	#ifdef USE_CLEARCOAT
		clearcoatRadiance += getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness );
	#endif
#endif`,Md=`#if defined( RE_IndirectDiffuse )
	#if defined( LAMBERT ) || defined( PHONG )
		irradiance += iblIrradiance;
	#endif
	RE_IndirectDiffuse( irradiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif
#if defined( RE_IndirectSpecular )
	RE_IndirectSpecular( radiance, iblIrradiance, clearcoatRadiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif`,yd=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	gl_FragDepth = vIsPerspective == 0.0 ? gl_FragCoord.z : log2( vFragDepth ) * logDepthBufFC * 0.5;
#endif`,Sd=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	uniform float logDepthBufFC;
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,bd=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,wd=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	vFragDepth = 1.0 + gl_Position.w;
	vIsPerspective = float( isPerspectiveMatrix( projectionMatrix ) );
#endif`,Ed=`#ifdef USE_MAP
	vec4 sampledDiffuseColor = texture2D( map, vMapUv );
	#ifdef DECODE_VIDEO_TEXTURE
		sampledDiffuseColor = sRGBTransferEOTF( sampledDiffuseColor );
	#endif
	diffuseColor *= sampledDiffuseColor;
#endif`,Td=`#ifdef USE_MAP
	uniform sampler2D map;
#endif`,Ad=`#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
	#if defined( USE_POINTS_UV )
		vec2 uv = vUv;
	#else
		vec2 uv = ( uvTransform * vec3( gl_PointCoord.x, 1.0 - gl_PointCoord.y, 1 ) ).xy;
	#endif
#endif
#ifdef USE_MAP
	diffuseColor *= texture2D( map, uv );
#endif
#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, uv ).g;
#endif`,Cd=`#if defined( USE_POINTS_UV )
	varying vec2 vUv;
#else
	#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
		uniform mat3 uvTransform;
	#endif
#endif
#ifdef USE_MAP
	uniform sampler2D map;
#endif
#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,Rd=`float metalnessFactor = metalness;
#ifdef USE_METALNESSMAP
	vec4 texelMetalness = texture2D( metalnessMap, vMetalnessMapUv );
	metalnessFactor *= texelMetalness.b;
#endif`,Pd=`#ifdef USE_METALNESSMAP
	uniform sampler2D metalnessMap;
#endif`,Dd=`#ifdef USE_INSTANCING_MORPH
	float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	float morphTargetBaseInfluence = texelFetch( morphTexture, ivec2( 0, gl_InstanceID ), 0 ).r;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		morphTargetInfluences[i] =  texelFetch( morphTexture, ivec2( i + 1, gl_InstanceID ), 0 ).r;
	}
#endif`,Ld=`#if defined( USE_MORPHCOLORS )
	vColor *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		#if defined( USE_COLOR_ALPHA )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ) * morphTargetInfluences[ i ];
		#elif defined( USE_COLOR )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ).rgb * morphTargetInfluences[ i ];
		#endif
	}
#endif`,Id=`#ifdef USE_MORPHNORMALS
	objectNormal *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) objectNormal += getMorph( gl_VertexID, i, 1 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,Ud=`#ifdef USE_MORPHTARGETS
	#ifndef USE_INSTANCING_MORPH
		uniform float morphTargetBaseInfluence;
		uniform float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	#endif
	uniform sampler2DArray morphTargetsTexture;
	uniform ivec2 morphTargetsTextureSize;
	vec4 getMorph( const in int vertexIndex, const in int morphTargetIndex, const in int offset ) {
		int texelIndex = vertexIndex * MORPHTARGETS_TEXTURE_STRIDE + offset;
		int y = texelIndex / morphTargetsTextureSize.x;
		int x = texelIndex - y * morphTargetsTextureSize.x;
		ivec3 morphUV = ivec3( x, y, morphTargetIndex );
		return texelFetch( morphTargetsTexture, morphUV, 0 );
	}
#endif`,Nd=`#ifdef USE_MORPHTARGETS
	transformed *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) transformed += getMorph( gl_VertexID, i, 0 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,Fd=`float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;
#ifdef FLAT_SHADED
	vec3 fdx = dFdx( vViewPosition );
	vec3 fdy = dFdy( vViewPosition );
	vec3 normal = normalize( cross( fdx, fdy ) );
#else
	vec3 normal = normalize( vNormal );
	#ifdef DOUBLE_SIDED
		normal *= faceDirection;
	#endif
#endif
#if defined( USE_NORMALMAP_TANGENTSPACE ) || defined( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY )
	#ifdef USE_TANGENT
		mat3 tbn = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn = getTangentFrame( - vViewPosition, normal,
		#if defined( USE_NORMALMAP )
			vNormalMapUv
		#elif defined( USE_CLEARCOAT_NORMALMAP )
			vClearcoatNormalMapUv
		#else
			vUv
		#endif
		);
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn[0] *= faceDirection;
		tbn[1] *= faceDirection;
	#endif
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	#ifdef USE_TANGENT
		mat3 tbn2 = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn2 = getTangentFrame( - vViewPosition, normal, vClearcoatNormalMapUv );
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn2[0] *= faceDirection;
		tbn2[1] *= faceDirection;
	#endif
#endif
vec3 nonPerturbedNormal = normal;`,Od=`#ifdef USE_NORMALMAP_OBJECTSPACE
	normal = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#ifdef FLIP_SIDED
		normal = - normal;
	#endif
	#ifdef DOUBLE_SIDED
		normal = normal * faceDirection;
	#endif
	normal = normalize( normalMatrix * normal );
#elif defined( USE_NORMALMAP_TANGENTSPACE )
	vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	mapN.xy *= normalScale;
	normal = normalize( tbn * mapN );
#elif defined( USE_BUMPMAP )
	normal = perturbNormalArb( - vViewPosition, normal, dHdxy_fwd(), faceDirection );
#endif`,zd=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,Bd=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,kd=`#ifndef FLAT_SHADED
	vNormal = normalize( transformedNormal );
	#ifdef USE_TANGENT
		vTangent = normalize( transformedTangent );
		vBitangent = normalize( cross( vNormal, vTangent ) * tangent.w );
	#endif
#endif`,Vd=`#ifdef USE_NORMALMAP
	uniform sampler2D normalMap;
	uniform vec2 normalScale;
#endif
#ifdef USE_NORMALMAP_OBJECTSPACE
	uniform mat3 normalMatrix;
#endif
#if ! defined ( USE_TANGENT ) && ( defined ( USE_NORMALMAP_TANGENTSPACE ) || defined ( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY ) )
	mat3 getTangentFrame( vec3 eye_pos, vec3 surf_norm, vec2 uv ) {
		vec3 q0 = dFdx( eye_pos.xyz );
		vec3 q1 = dFdy( eye_pos.xyz );
		vec2 st0 = dFdx( uv.st );
		vec2 st1 = dFdy( uv.st );
		vec3 N = surf_norm;
		vec3 q1perp = cross( q1, N );
		vec3 q0perp = cross( N, q0 );
		vec3 T = q1perp * st0.x + q0perp * st1.x;
		vec3 B = q1perp * st0.y + q0perp * st1.y;
		float det = max( dot( T, T ), dot( B, B ) );
		float scale = ( det == 0.0 ) ? 0.0 : inversesqrt( det );
		return mat3( T * scale, B * scale, N );
	}
#endif`,Gd=`#ifdef USE_CLEARCOAT
	vec3 clearcoatNormal = nonPerturbedNormal;
#endif`,Hd=`#ifdef USE_CLEARCOAT_NORMALMAP
	vec3 clearcoatMapN = texture2D( clearcoatNormalMap, vClearcoatNormalMapUv ).xyz * 2.0 - 1.0;
	clearcoatMapN.xy *= clearcoatNormalScale;
	clearcoatNormal = normalize( tbn2 * clearcoatMapN );
#endif`,Wd=`#ifdef USE_CLEARCOATMAP
	uniform sampler2D clearcoatMap;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform sampler2D clearcoatNormalMap;
	uniform vec2 clearcoatNormalScale;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform sampler2D clearcoatRoughnessMap;
#endif`,Xd=`#ifdef USE_IRIDESCENCEMAP
	uniform sampler2D iridescenceMap;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform sampler2D iridescenceThicknessMap;
#endif`,qd=`#ifdef OPAQUE
diffuseColor.a = 1.0;
#endif
#ifdef USE_TRANSMISSION
diffuseColor.a *= material.transmissionAlpha;
#endif
gl_FragColor = vec4( outgoingLight, diffuseColor.a );`,Yd=`vec3 packNormalToRGB( const in vec3 normal ) {
	return normalize( normal ) * 0.5 + 0.5;
}
vec3 unpackRGBToNormal( const in vec3 rgb ) {
	return 2.0 * rgb.xyz - 1.0;
}
const float PackUpscale = 256. / 255.;const float UnpackDownscale = 255. / 256.;const float ShiftRight8 = 1. / 256.;
const float Inv255 = 1. / 255.;
const vec4 PackFactors = vec4( 1.0, 256.0, 256.0 * 256.0, 256.0 * 256.0 * 256.0 );
const vec2 UnpackFactors2 = vec2( UnpackDownscale, 1.0 / PackFactors.g );
const vec3 UnpackFactors3 = vec3( UnpackDownscale / PackFactors.rg, 1.0 / PackFactors.b );
const vec4 UnpackFactors4 = vec4( UnpackDownscale / PackFactors.rgb, 1.0 / PackFactors.a );
vec4 packDepthToRGBA( const in float v ) {
	if( v <= 0.0 )
		return vec4( 0., 0., 0., 0. );
	if( v >= 1.0 )
		return vec4( 1., 1., 1., 1. );
	float vuf;
	float af = modf( v * PackFactors.a, vuf );
	float bf = modf( vuf * ShiftRight8, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec4( vuf * Inv255, gf * PackUpscale, bf * PackUpscale, af );
}
vec3 packDepthToRGB( const in float v ) {
	if( v <= 0.0 )
		return vec3( 0., 0., 0. );
	if( v >= 1.0 )
		return vec3( 1., 1., 1. );
	float vuf;
	float bf = modf( v * PackFactors.b, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec3( vuf * Inv255, gf * PackUpscale, bf );
}
vec2 packDepthToRG( const in float v ) {
	if( v <= 0.0 )
		return vec2( 0., 0. );
	if( v >= 1.0 )
		return vec2( 1., 1. );
	float vuf;
	float gf = modf( v * 256., vuf );
	return vec2( vuf * Inv255, gf );
}
float unpackRGBAToDepth( const in vec4 v ) {
	return dot( v, UnpackFactors4 );
}
float unpackRGBToDepth( const in vec3 v ) {
	return dot( v, UnpackFactors3 );
}
float unpackRGToDepth( const in vec2 v ) {
	return v.r * UnpackFactors2.r + v.g * UnpackFactors2.g;
}
vec4 pack2HalfToRGBA( const in vec2 v ) {
	vec4 r = vec4( v.x, fract( v.x * 255.0 ), v.y, fract( v.y * 255.0 ) );
	return vec4( r.x - r.y / 255.0, r.y, r.z - r.w / 255.0, r.w );
}
vec2 unpackRGBATo2Half( const in vec4 v ) {
	return vec2( v.x + ( v.y / 255.0 ), v.z + ( v.w / 255.0 ) );
}
float viewZToOrthographicDepth( const in float viewZ, const in float near, const in float far ) {
	return ( viewZ + near ) / ( near - far );
}
float orthographicDepthToViewZ( const in float depth, const in float near, const in float far ) {
	#ifdef USE_REVERSED_DEPTH_BUFFER
	
		return depth * ( far - near ) - far;
	#else
		return depth * ( near - far ) - near;
	#endif
}
float viewZToPerspectiveDepth( const in float viewZ, const in float near, const in float far ) {
	return ( ( near + viewZ ) * far ) / ( ( far - near ) * viewZ );
}
float perspectiveDepthToViewZ( const in float depth, const in float near, const in float far ) {
	
	#ifdef USE_REVERSED_DEPTH_BUFFER
		return ( near * far ) / ( ( near - far ) * depth - near );
	#else
		return ( near * far ) / ( ( far - near ) * depth - far );
	#endif
}`,jd=`#ifdef PREMULTIPLIED_ALPHA
	gl_FragColor.rgb *= gl_FragColor.a;
#endif`,Zd=`vec4 mvPosition = vec4( transformed, 1.0 );
#ifdef USE_BATCHING
	mvPosition = batchingMatrix * mvPosition;
#endif
#ifdef USE_INSTANCING
	mvPosition = instanceMatrix * mvPosition;
#endif
mvPosition = modelViewMatrix * mvPosition;
gl_Position = projectionMatrix * mvPosition;`,Kd=`#ifdef DITHERING
	gl_FragColor.rgb = dithering( gl_FragColor.rgb );
#endif`,Jd=`#ifdef DITHERING
	vec3 dithering( vec3 color ) {
		float grid_position = rand( gl_FragCoord.xy );
		vec3 dither_shift_RGB = vec3( 0.25 / 255.0, -0.25 / 255.0, 0.25 / 255.0 );
		dither_shift_RGB = mix( 2.0 * dither_shift_RGB, -2.0 * dither_shift_RGB, grid_position );
		return color + dither_shift_RGB;
	}
#endif`,$d=`float roughnessFactor = roughness;
#ifdef USE_ROUGHNESSMAP
	vec4 texelRoughness = texture2D( roughnessMap, vRoughnessMapUv );
	roughnessFactor *= texelRoughness.g;
#endif`,Qd=`#ifdef USE_ROUGHNESSMAP
	uniform sampler2D roughnessMap;
#endif`,tp=`#if NUM_SPOT_LIGHT_COORDS > 0
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#if NUM_SPOT_LIGHT_MAPS > 0
	uniform sampler2D spotLightMap[ NUM_SPOT_LIGHT_MAPS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform sampler2DShadow directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		#else
			uniform sampler2D directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		#endif
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform sampler2DShadow spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		#else
			uniform sampler2D spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		#endif
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform samplerCubeShadow pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		#elif defined( SHADOWMAP_TYPE_BASIC )
			uniform samplerCube pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		#endif
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
	#if defined( SHADOWMAP_TYPE_PCF )
		float interleavedGradientNoise( vec2 position ) {
			return fract( 52.9829189 * fract( dot( position, vec2( 0.06711056, 0.00583715 ) ) ) );
		}
		vec2 vogelDiskSample( int sampleIndex, int samplesCount, float phi ) {
			const float goldenAngle = 2.399963229728653;
			float r = sqrt( ( float( sampleIndex ) + 0.5 ) / float( samplesCount ) );
			float theta = float( sampleIndex ) * goldenAngle + phi;
			return vec2( cos( theta ), sin( theta ) ) * r;
		}
	#endif
	#if defined( SHADOWMAP_TYPE_PCF )
		float getShadow( sampler2DShadow shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			shadowCoord.z += shadowBias;
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
				float radius = shadowRadius * texelSize.x;
				float phi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2;
				shadow = (
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 0, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 1, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 2, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 3, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 4, 5, phi ) * radius, shadowCoord.z ) )
				) * 0.2;
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#elif defined( SHADOWMAP_TYPE_VSM )
		float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				shadowCoord.z -= shadowBias;
			#else
				shadowCoord.z += shadowBias;
			#endif
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				vec2 distribution = texture2D( shadowMap, shadowCoord.xy ).rg;
				float mean = distribution.x;
				float variance = distribution.y * distribution.y;
				#ifdef USE_REVERSED_DEPTH_BUFFER
					float hard_shadow = step( mean, shadowCoord.z );
				#else
					float hard_shadow = step( shadowCoord.z, mean );
				#endif
				
				if ( hard_shadow == 1.0 ) {
					shadow = 1.0;
				} else {
					variance = max( variance, 0.0000001 );
					float d = shadowCoord.z - mean;
					float p_max = variance / ( variance + d * d );
					p_max = clamp( ( p_max - 0.3 ) / 0.65, 0.0, 1.0 );
					shadow = max( hard_shadow, p_max );
				}
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#else
		float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				shadowCoord.z -= shadowBias;
			#else
				shadowCoord.z += shadowBias;
			#endif
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				float depth = texture2D( shadowMap, shadowCoord.xy ).r;
				#ifdef USE_REVERSED_DEPTH_BUFFER
					shadow = step( depth, shadowCoord.z );
				#else
					shadow = step( shadowCoord.z, depth );
				#endif
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
	#if defined( SHADOWMAP_TYPE_PCF )
	float getPointShadow( samplerCubeShadow shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		vec3 bd3D = normalize( lightToPosition );
		vec3 absVec = abs( lightToPosition );
		float viewSpaceZ = max( max( absVec.x, absVec.y ), absVec.z );
		if ( viewSpaceZ - shadowCameraFar <= 0.0 && viewSpaceZ - shadowCameraNear >= 0.0 ) {
			#ifdef USE_REVERSED_DEPTH_BUFFER
				float dp = ( shadowCameraNear * ( shadowCameraFar - viewSpaceZ ) ) / ( viewSpaceZ * ( shadowCameraFar - shadowCameraNear ) );
				dp -= shadowBias;
			#else
				float dp = ( shadowCameraFar * ( viewSpaceZ - shadowCameraNear ) ) / ( viewSpaceZ * ( shadowCameraFar - shadowCameraNear ) );
				dp += shadowBias;
			#endif
			float texelSize = shadowRadius / shadowMapSize.x;
			vec3 absDir = abs( bd3D );
			vec3 tangent = absDir.x > absDir.z ? vec3( 0.0, 1.0, 0.0 ) : vec3( 1.0, 0.0, 0.0 );
			tangent = normalize( cross( bd3D, tangent ) );
			vec3 bitangent = cross( bd3D, tangent );
			float phi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2;
			vec2 sample0 = vogelDiskSample( 0, 5, phi );
			vec2 sample1 = vogelDiskSample( 1, 5, phi );
			vec2 sample2 = vogelDiskSample( 2, 5, phi );
			vec2 sample3 = vogelDiskSample( 3, 5, phi );
			vec2 sample4 = vogelDiskSample( 4, 5, phi );
			shadow = (
				texture( shadowMap, vec4( bd3D + ( tangent * sample0.x + bitangent * sample0.y ) * texelSize, dp ) ) +
				texture( shadowMap, vec4( bd3D + ( tangent * sample1.x + bitangent * sample1.y ) * texelSize, dp ) ) +
				texture( shadowMap, vec4( bd3D + ( tangent * sample2.x + bitangent * sample2.y ) * texelSize, dp ) ) +
				texture( shadowMap, vec4( bd3D + ( tangent * sample3.x + bitangent * sample3.y ) * texelSize, dp ) ) +
				texture( shadowMap, vec4( bd3D + ( tangent * sample4.x + bitangent * sample4.y ) * texelSize, dp ) )
			) * 0.2;
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	#elif defined( SHADOWMAP_TYPE_BASIC )
	float getPointShadow( samplerCube shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		vec3 absVec = abs( lightToPosition );
		float viewSpaceZ = max( max( absVec.x, absVec.y ), absVec.z );
		if ( viewSpaceZ - shadowCameraFar <= 0.0 && viewSpaceZ - shadowCameraNear >= 0.0 ) {
			float dp = ( shadowCameraFar * ( viewSpaceZ - shadowCameraNear ) ) / ( viewSpaceZ * ( shadowCameraFar - shadowCameraNear ) );
			dp += shadowBias;
			vec3 bd3D = normalize( lightToPosition );
			float depth = textureCube( shadowMap, bd3D ).r;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				depth = 1.0 - depth;
			#endif
			shadow = step( dp, depth );
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	#endif
	#endif
#endif`,ep=`#if NUM_SPOT_LIGHT_COORDS > 0
	uniform mat4 spotLightMatrix[ NUM_SPOT_LIGHT_COORDS ];
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform mat4 pointShadowMatrix[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
#endif`,np=`#if ( defined( USE_SHADOWMAP ) && ( NUM_DIR_LIGHT_SHADOWS > 0 || NUM_POINT_LIGHT_SHADOWS > 0 ) ) || ( NUM_SPOT_LIGHT_COORDS > 0 )
	vec3 shadowWorldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
	vec4 shadowWorldPosition;
#endif
#if defined( USE_SHADOWMAP )
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias, 0 );
			vDirectionalShadowCoord[ i ] = directionalShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * pointLightShadows[ i ].shadowNormalBias, 0 );
			vPointShadowCoord[ i ] = pointShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
#endif
#if NUM_SPOT_LIGHT_COORDS > 0
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_COORDS; i ++ ) {
		shadowWorldPosition = worldPosition;
		#if ( defined( USE_SHADOWMAP ) && UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
			shadowWorldPosition.xyz += shadowWorldNormal * spotLightShadows[ i ].shadowNormalBias;
		#endif
		vSpotLightCoord[ i ] = spotLightMatrix[ i ] * shadowWorldPosition;
	}
	#pragma unroll_loop_end
#endif`,ip=`float getShadowMask() {
	float shadow = 1.0;
	#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
		directionalLight = directionalLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( directionalShadowMap[ i ], directionalLight.shadowMapSize, directionalLight.shadowIntensity, directionalLight.shadowBias, directionalLight.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_SHADOWS; i ++ ) {
		spotLight = spotLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( spotShadowMap[ i ], spotLight.shadowMapSize, spotLight.shadowIntensity, spotLight.shadowBias, spotLight.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0 && ( defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_BASIC ) )
	PointLightShadow pointLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
		pointLight = pointLightShadows[ i ];
		shadow *= receiveShadow ? getPointShadow( pointShadowMap[ i ], pointLight.shadowMapSize, pointLight.shadowIntensity, pointLight.shadowBias, pointLight.shadowRadius, vPointShadowCoord[ i ], pointLight.shadowCameraNear, pointLight.shadowCameraFar ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#endif
	return shadow;
}`,sp=`#ifdef USE_SKINNING
	mat4 boneMatX = getBoneMatrix( skinIndex.x );
	mat4 boneMatY = getBoneMatrix( skinIndex.y );
	mat4 boneMatZ = getBoneMatrix( skinIndex.z );
	mat4 boneMatW = getBoneMatrix( skinIndex.w );
#endif`,rp=`#ifdef USE_SKINNING
	uniform mat4 bindMatrix;
	uniform mat4 bindMatrixInverse;
	uniform highp sampler2D boneTexture;
	mat4 getBoneMatrix( const in float i ) {
		int size = textureSize( boneTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( boneTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( boneTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( boneTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( boneTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
#endif`,op=`#ifdef USE_SKINNING
	vec4 skinVertex = bindMatrix * vec4( transformed, 1.0 );
	vec4 skinned = vec4( 0.0 );
	skinned += boneMatX * skinVertex * skinWeight.x;
	skinned += boneMatY * skinVertex * skinWeight.y;
	skinned += boneMatZ * skinVertex * skinWeight.z;
	skinned += boneMatW * skinVertex * skinWeight.w;
	transformed = ( bindMatrixInverse * skinned ).xyz;
#endif`,ap=`#ifdef USE_SKINNING
	mat4 skinMatrix = mat4( 0.0 );
	skinMatrix += skinWeight.x * boneMatX;
	skinMatrix += skinWeight.y * boneMatY;
	skinMatrix += skinWeight.z * boneMatZ;
	skinMatrix += skinWeight.w * boneMatW;
	skinMatrix = bindMatrixInverse * skinMatrix * bindMatrix;
	objectNormal = vec4( skinMatrix * vec4( objectNormal, 0.0 ) ).xyz;
	#ifdef USE_TANGENT
		objectTangent = vec4( skinMatrix * vec4( objectTangent, 0.0 ) ).xyz;
	#endif
#endif`,lp=`float specularStrength;
#ifdef USE_SPECULARMAP
	vec4 texelSpecular = texture2D( specularMap, vSpecularMapUv );
	specularStrength = texelSpecular.r;
#else
	specularStrength = 1.0;
#endif`,cp=`#ifdef USE_SPECULARMAP
	uniform sampler2D specularMap;
#endif`,hp=`#if defined( TONE_MAPPING )
	gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif`,up=`#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
uniform float toneMappingExposure;
vec3 LinearToneMapping( vec3 color ) {
	return saturate( toneMappingExposure * color );
}
vec3 ReinhardToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	return saturate( color / ( vec3( 1.0 ) + color ) );
}
vec3 CineonToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	color = max( vec3( 0.0 ), color - 0.004 );
	return pow( ( color * ( 6.2 * color + 0.5 ) ) / ( color * ( 6.2 * color + 1.7 ) + 0.06 ), vec3( 2.2 ) );
}
vec3 RRTAndODTFit( vec3 v ) {
	vec3 a = v * ( v + 0.0245786 ) - 0.000090537;
	vec3 b = v * ( 0.983729 * v + 0.4329510 ) + 0.238081;
	return a / b;
}
vec3 ACESFilmicToneMapping( vec3 color ) {
	const mat3 ACESInputMat = mat3(
		vec3( 0.59719, 0.07600, 0.02840 ),		vec3( 0.35458, 0.90834, 0.13383 ),
		vec3( 0.04823, 0.01566, 0.83777 )
	);
	const mat3 ACESOutputMat = mat3(
		vec3(  1.60475, -0.10208, -0.00327 ),		vec3( -0.53108,  1.10813, -0.07276 ),
		vec3( -0.07367, -0.00605,  1.07602 )
	);
	color *= toneMappingExposure / 0.6;
	color = ACESInputMat * color;
	color = RRTAndODTFit( color );
	color = ACESOutputMat * color;
	return saturate( color );
}
const mat3 LINEAR_REC2020_TO_LINEAR_SRGB = mat3(
	vec3( 1.6605, - 0.1246, - 0.0182 ),
	vec3( - 0.5876, 1.1329, - 0.1006 ),
	vec3( - 0.0728, - 0.0083, 1.1187 )
);
const mat3 LINEAR_SRGB_TO_LINEAR_REC2020 = mat3(
	vec3( 0.6274, 0.0691, 0.0164 ),
	vec3( 0.3293, 0.9195, 0.0880 ),
	vec3( 0.0433, 0.0113, 0.8956 )
);
vec3 agxDefaultContrastApprox( vec3 x ) {
	vec3 x2 = x * x;
	vec3 x4 = x2 * x2;
	return + 15.5 * x4 * x2
		- 40.14 * x4 * x
		+ 31.96 * x4
		- 6.868 * x2 * x
		+ 0.4298 * x2
		+ 0.1191 * x
		- 0.00232;
}
vec3 AgXToneMapping( vec3 color ) {
	const mat3 AgXInsetMatrix = mat3(
		vec3( 0.856627153315983, 0.137318972929847, 0.11189821299995 ),
		vec3( 0.0951212405381588, 0.761241990602591, 0.0767994186031903 ),
		vec3( 0.0482516061458583, 0.101439036467562, 0.811302368396859 )
	);
	const mat3 AgXOutsetMatrix = mat3(
		vec3( 1.1271005818144368, - 0.1413297634984383, - 0.14132976349843826 ),
		vec3( - 0.11060664309660323, 1.157823702216272, - 0.11060664309660294 ),
		vec3( - 0.016493938717834573, - 0.016493938717834257, 1.2519364065950405 )
	);
	const float AgxMinEv = - 12.47393;	const float AgxMaxEv = 4.026069;
	color *= toneMappingExposure;
	color = LINEAR_SRGB_TO_LINEAR_REC2020 * color;
	color = AgXInsetMatrix * color;
	color = max( color, 1e-10 );	color = log2( color );
	color = ( color - AgxMinEv ) / ( AgxMaxEv - AgxMinEv );
	color = clamp( color, 0.0, 1.0 );
	color = agxDefaultContrastApprox( color );
	color = AgXOutsetMatrix * color;
	color = pow( max( vec3( 0.0 ), color ), vec3( 2.2 ) );
	color = LINEAR_REC2020_TO_LINEAR_SRGB * color;
	color = clamp( color, 0.0, 1.0 );
	return color;
}
vec3 NeutralToneMapping( vec3 color ) {
	const float StartCompression = 0.8 - 0.04;
	const float Desaturation = 0.15;
	color *= toneMappingExposure;
	float x = min( color.r, min( color.g, color.b ) );
	float offset = x < 0.08 ? x - 6.25 * x * x : 0.04;
	color -= offset;
	float peak = max( color.r, max( color.g, color.b ) );
	if ( peak < StartCompression ) return color;
	float d = 1. - StartCompression;
	float newPeak = 1. - d * d / ( peak + d - StartCompression );
	color *= newPeak / peak;
	float g = 1. - 1. / ( Desaturation * ( peak - newPeak ) + 1. );
	return mix( color, vec3( newPeak ), g );
}
vec3 CustomToneMapping( vec3 color ) { return color; }`,fp=`#ifdef USE_TRANSMISSION
	material.transmission = transmission;
	material.transmissionAlpha = 1.0;
	material.thickness = thickness;
	material.attenuationDistance = attenuationDistance;
	material.attenuationColor = attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		material.transmission *= texture2D( transmissionMap, vTransmissionMapUv ).r;
	#endif
	#ifdef USE_THICKNESSMAP
		material.thickness *= texture2D( thicknessMap, vThicknessMapUv ).g;
	#endif
	vec3 pos = vWorldPosition;
	vec3 v = normalize( cameraPosition - pos );
	vec3 n = inverseTransformDirection( normal, viewMatrix );
	vec4 transmitted = getIBLVolumeRefraction(
		n, v, material.roughness, material.diffuseContribution, material.specularColorBlended, material.specularF90,
		pos, modelMatrix, viewMatrix, projectionMatrix, material.dispersion, material.ior, material.thickness,
		material.attenuationColor, material.attenuationDistance );
	material.transmissionAlpha = mix( material.transmissionAlpha, transmitted.a, material.transmission );
	totalDiffuse = mix( totalDiffuse, transmitted.rgb, material.transmission );
#endif`,dp=`#ifdef USE_TRANSMISSION
	uniform float transmission;
	uniform float thickness;
	uniform float attenuationDistance;
	uniform vec3 attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		uniform sampler2D transmissionMap;
	#endif
	#ifdef USE_THICKNESSMAP
		uniform sampler2D thicknessMap;
	#endif
	uniform vec2 transmissionSamplerSize;
	uniform sampler2D transmissionSamplerMap;
	uniform mat4 modelMatrix;
	uniform mat4 projectionMatrix;
	varying vec3 vWorldPosition;
	float w0( float a ) {
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - a + 3.0 ) - 3.0 ) + 1.0 );
	}
	float w1( float a ) {
		return ( 1.0 / 6.0 ) * ( a *  a * ( 3.0 * a - 6.0 ) + 4.0 );
	}
	float w2( float a ){
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - 3.0 * a + 3.0 ) + 3.0 ) + 1.0 );
	}
	float w3( float a ) {
		return ( 1.0 / 6.0 ) * ( a * a * a );
	}
	float g0( float a ) {
		return w0( a ) + w1( a );
	}
	float g1( float a ) {
		return w2( a ) + w3( a );
	}
	float h0( float a ) {
		return - 1.0 + w1( a ) / ( w0( a ) + w1( a ) );
	}
	float h1( float a ) {
		return 1.0 + w3( a ) / ( w2( a ) + w3( a ) );
	}
	vec4 bicubic( sampler2D tex, vec2 uv, vec4 texelSize, float lod ) {
		uv = uv * texelSize.zw + 0.5;
		vec2 iuv = floor( uv );
		vec2 fuv = fract( uv );
		float g0x = g0( fuv.x );
		float g1x = g1( fuv.x );
		float h0x = h0( fuv.x );
		float h1x = h1( fuv.x );
		float h0y = h0( fuv.y );
		float h1y = h1( fuv.y );
		vec2 p0 = ( vec2( iuv.x + h0x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p1 = ( vec2( iuv.x + h1x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p2 = ( vec2( iuv.x + h0x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		vec2 p3 = ( vec2( iuv.x + h1x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		return g0( fuv.y ) * ( g0x * textureLod( tex, p0, lod ) + g1x * textureLod( tex, p1, lod ) ) +
			g1( fuv.y ) * ( g0x * textureLod( tex, p2, lod ) + g1x * textureLod( tex, p3, lod ) );
	}
	vec4 textureBicubic( sampler2D sampler, vec2 uv, float lod ) {
		vec2 fLodSize = vec2( textureSize( sampler, int( lod ) ) );
		vec2 cLodSize = vec2( textureSize( sampler, int( lod + 1.0 ) ) );
		vec2 fLodSizeInv = 1.0 / fLodSize;
		vec2 cLodSizeInv = 1.0 / cLodSize;
		vec4 fSample = bicubic( sampler, uv, vec4( fLodSizeInv, fLodSize ), floor( lod ) );
		vec4 cSample = bicubic( sampler, uv, vec4( cLodSizeInv, cLodSize ), ceil( lod ) );
		return mix( fSample, cSample, fract( lod ) );
	}
	vec3 getVolumeTransmissionRay( const in vec3 n, const in vec3 v, const in float thickness, const in float ior, const in mat4 modelMatrix ) {
		vec3 refractionVector = refract( - v, normalize( n ), 1.0 / ior );
		vec3 modelScale;
		modelScale.x = length( vec3( modelMatrix[ 0 ].xyz ) );
		modelScale.y = length( vec3( modelMatrix[ 1 ].xyz ) );
		modelScale.z = length( vec3( modelMatrix[ 2 ].xyz ) );
		return normalize( refractionVector ) * thickness * modelScale;
	}
	float applyIorToRoughness( const in float roughness, const in float ior ) {
		return roughness * clamp( ior * 2.0 - 2.0, 0.0, 1.0 );
	}
	vec4 getTransmissionSample( const in vec2 fragCoord, const in float roughness, const in float ior ) {
		float lod = log2( transmissionSamplerSize.x ) * applyIorToRoughness( roughness, ior );
		return textureBicubic( transmissionSamplerMap, fragCoord.xy, lod );
	}
	vec3 volumeAttenuation( const in float transmissionDistance, const in vec3 attenuationColor, const in float attenuationDistance ) {
		if ( isinf( attenuationDistance ) ) {
			return vec3( 1.0 );
		} else {
			vec3 attenuationCoefficient = -log( attenuationColor ) / attenuationDistance;
			vec3 transmittance = exp( - attenuationCoefficient * transmissionDistance );			return transmittance;
		}
	}
	vec4 getIBLVolumeRefraction( const in vec3 n, const in vec3 v, const in float roughness, const in vec3 diffuseColor,
		const in vec3 specularColor, const in float specularF90, const in vec3 position, const in mat4 modelMatrix,
		const in mat4 viewMatrix, const in mat4 projMatrix, const in float dispersion, const in float ior, const in float thickness,
		const in vec3 attenuationColor, const in float attenuationDistance ) {
		vec4 transmittedLight;
		vec3 transmittance;
		#ifdef USE_DISPERSION
			float halfSpread = ( ior - 1.0 ) * 0.025 * dispersion;
			vec3 iors = vec3( ior - halfSpread, ior, ior + halfSpread );
			for ( int i = 0; i < 3; i ++ ) {
				vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, iors[ i ], modelMatrix );
				vec3 refractedRayExit = position + transmissionRay;
				vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
				vec2 refractionCoords = ndcPos.xy / ndcPos.w;
				refractionCoords += 1.0;
				refractionCoords /= 2.0;
				vec4 transmissionSample = getTransmissionSample( refractionCoords, roughness, iors[ i ] );
				transmittedLight[ i ] = transmissionSample[ i ];
				transmittedLight.a += transmissionSample.a;
				transmittance[ i ] = diffuseColor[ i ] * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance )[ i ];
			}
			transmittedLight.a /= 3.0;
		#else
			vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, ior, modelMatrix );
			vec3 refractedRayExit = position + transmissionRay;
			vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
			vec2 refractionCoords = ndcPos.xy / ndcPos.w;
			refractionCoords += 1.0;
			refractionCoords /= 2.0;
			transmittedLight = getTransmissionSample( refractionCoords, roughness, ior );
			transmittance = diffuseColor * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance );
		#endif
		vec3 attenuatedColor = transmittance * transmittedLight.rgb;
		vec3 F = EnvironmentBRDF( n, v, specularColor, specularF90, roughness );
		float transmittanceFactor = ( transmittance.r + transmittance.g + transmittance.b ) / 3.0;
		return vec4( ( 1.0 - F ) * attenuatedColor, 1.0 - ( 1.0 - transmittedLight.a ) * transmittanceFactor );
	}
#endif`,pp=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_SPECULARMAP
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,mp=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	uniform mat3 mapTransform;
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	uniform mat3 alphaMapTransform;
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	uniform mat3 lightMapTransform;
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	uniform mat3 aoMapTransform;
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	uniform mat3 bumpMapTransform;
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	uniform mat3 normalMapTransform;
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_DISPLACEMENTMAP
	uniform mat3 displacementMapTransform;
	varying vec2 vDisplacementMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	uniform mat3 emissiveMapTransform;
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	uniform mat3 metalnessMapTransform;
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	uniform mat3 roughnessMapTransform;
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	uniform mat3 anisotropyMapTransform;
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	uniform mat3 clearcoatMapTransform;
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform mat3 clearcoatNormalMapTransform;
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform mat3 clearcoatRoughnessMapTransform;
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	uniform mat3 sheenColorMapTransform;
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	uniform mat3 sheenRoughnessMapTransform;
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	uniform mat3 iridescenceMapTransform;
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform mat3 iridescenceThicknessMapTransform;
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SPECULARMAP
	uniform mat3 specularMapTransform;
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	uniform mat3 specularColorMapTransform;
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	uniform mat3 specularIntensityMapTransform;
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,gp=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	vUv = vec3( uv, 1 ).xy;
#endif
#ifdef USE_MAP
	vMapUv = ( mapTransform * vec3( MAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ALPHAMAP
	vAlphaMapUv = ( alphaMapTransform * vec3( ALPHAMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_LIGHTMAP
	vLightMapUv = ( lightMapTransform * vec3( LIGHTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_AOMAP
	vAoMapUv = ( aoMapTransform * vec3( AOMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_BUMPMAP
	vBumpMapUv = ( bumpMapTransform * vec3( BUMPMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_NORMALMAP
	vNormalMapUv = ( normalMapTransform * vec3( NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_DISPLACEMENTMAP
	vDisplacementMapUv = ( displacementMapTransform * vec3( DISPLACEMENTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_EMISSIVEMAP
	vEmissiveMapUv = ( emissiveMapTransform * vec3( EMISSIVEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_METALNESSMAP
	vMetalnessMapUv = ( metalnessMapTransform * vec3( METALNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ROUGHNESSMAP
	vRoughnessMapUv = ( roughnessMapTransform * vec3( ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ANISOTROPYMAP
	vAnisotropyMapUv = ( anisotropyMapTransform * vec3( ANISOTROPYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOATMAP
	vClearcoatMapUv = ( clearcoatMapTransform * vec3( CLEARCOATMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	vClearcoatNormalMapUv = ( clearcoatNormalMapTransform * vec3( CLEARCOAT_NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	vClearcoatRoughnessMapUv = ( clearcoatRoughnessMapTransform * vec3( CLEARCOAT_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCEMAP
	vIridescenceMapUv = ( iridescenceMapTransform * vec3( IRIDESCENCEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	vIridescenceThicknessMapUv = ( iridescenceThicknessMapTransform * vec3( IRIDESCENCE_THICKNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_COLORMAP
	vSheenColorMapUv = ( sheenColorMapTransform * vec3( SHEEN_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	vSheenRoughnessMapUv = ( sheenRoughnessMapTransform * vec3( SHEEN_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULARMAP
	vSpecularMapUv = ( specularMapTransform * vec3( SPECULARMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_COLORMAP
	vSpecularColorMapUv = ( specularColorMapTransform * vec3( SPECULAR_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	vSpecularIntensityMapUv = ( specularIntensityMapTransform * vec3( SPECULAR_INTENSITYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_TRANSMISSIONMAP
	vTransmissionMapUv = ( transmissionMapTransform * vec3( TRANSMISSIONMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_THICKNESSMAP
	vThicknessMapUv = ( thicknessMapTransform * vec3( THICKNESSMAP_UV, 1 ) ).xy;
#endif`,xp=`#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0
	vec4 worldPosition = vec4( transformed, 1.0 );
	#ifdef USE_BATCHING
		worldPosition = batchingMatrix * worldPosition;
	#endif
	#ifdef USE_INSTANCING
		worldPosition = instanceMatrix * worldPosition;
	#endif
	worldPosition = modelMatrix * worldPosition;
#endif`;const _p=`varying vec2 vUv;
uniform mat3 uvTransform;
void main() {
	vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	gl_Position = vec4( position.xy, 1.0, 1.0 );
}`,vp=`uniform sampler2D t2D;
uniform float backgroundIntensity;
varying vec2 vUv;
void main() {
	vec4 texColor = texture2D( t2D, vUv );
	#ifdef DECODE_VIDEO_TEXTURE
		texColor = vec4( mix( pow( texColor.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), texColor.rgb * 0.0773993808, vec3( lessThanEqual( texColor.rgb, vec3( 0.04045 ) ) ) ), texColor.w );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Mp=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,yp=`#ifdef ENVMAP_TYPE_CUBE
	uniform samplerCube envMap;
#elif defined( ENVMAP_TYPE_CUBE_UV )
	uniform sampler2D envMap;
#endif
uniform float flipEnvMap;
uniform float backgroundBlurriness;
uniform float backgroundIntensity;
uniform mat3 backgroundRotation;
varying vec3 vWorldDirection;
#include <cube_uv_reflection_fragment>
void main() {
	#ifdef ENVMAP_TYPE_CUBE
		vec4 texColor = textureCube( envMap, backgroundRotation * vec3( flipEnvMap * vWorldDirection.x, vWorldDirection.yz ) );
	#elif defined( ENVMAP_TYPE_CUBE_UV )
		vec4 texColor = textureCubeUV( envMap, backgroundRotation * vWorldDirection, backgroundBlurriness );
	#else
		vec4 texColor = vec4( 0.0, 0.0, 0.0, 1.0 );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Sp=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,bp=`uniform samplerCube tCube;
uniform float tFlip;
uniform float opacity;
varying vec3 vWorldDirection;
void main() {
	vec4 texColor = textureCube( tCube, vec3( tFlip * vWorldDirection.x, vWorldDirection.yz ) );
	gl_FragColor = texColor;
	gl_FragColor.a *= opacity;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,wp=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
varying vec2 vHighPrecisionZW;
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vHighPrecisionZW = gl_Position.zw;
}`,Ep=`#if DEPTH_PACKING == 3200
	uniform float opacity;
#endif
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
varying vec2 vHighPrecisionZW;
void main() {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#if DEPTH_PACKING == 3200
		diffuseColor.a = opacity;
	#endif
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <logdepthbuf_fragment>
	#ifdef USE_REVERSED_DEPTH_BUFFER
		float fragCoordZ = vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ];
	#else
		float fragCoordZ = 0.5 * vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ] + 0.5;
	#endif
	#if DEPTH_PACKING == 3200
		gl_FragColor = vec4( vec3( 1.0 - fragCoordZ ), opacity );
	#elif DEPTH_PACKING == 3201
		gl_FragColor = packDepthToRGBA( fragCoordZ );
	#elif DEPTH_PACKING == 3202
		gl_FragColor = vec4( packDepthToRGB( fragCoordZ ), 1.0 );
	#elif DEPTH_PACKING == 3203
		gl_FragColor = vec4( packDepthToRG( fragCoordZ ), 0.0, 1.0 );
	#endif
}`,Tp=`#define DISTANCE
varying vec3 vWorldPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <worldpos_vertex>
	#include <clipping_planes_vertex>
	vWorldPosition = worldPosition.xyz;
}`,Ap=`#define DISTANCE
uniform vec3 referencePosition;
uniform float nearDistance;
uniform float farDistance;
varying vec3 vWorldPosition;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <clipping_planes_pars_fragment>
void main () {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	float dist = length( vWorldPosition - referencePosition );
	dist = ( dist - nearDistance ) / ( farDistance - nearDistance );
	dist = saturate( dist );
	gl_FragColor = vec4( dist, 0.0, 0.0, 1.0 );
}`,Cp=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
}`,Rp=`uniform sampler2D tEquirect;
varying vec3 vWorldDirection;
#include <common>
void main() {
	vec3 direction = normalize( vWorldDirection );
	vec2 sampleUV = equirectUv( direction );
	gl_FragColor = texture2D( tEquirect, sampleUV );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,Pp=`uniform float scale;
attribute float lineDistance;
varying float vLineDistance;
#include <common>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	vLineDistance = scale * lineDistance;
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,Dp=`uniform vec3 diffuse;
uniform float opacity;
uniform float dashSize;
uniform float totalSize;
varying float vLineDistance;
#include <common>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	if ( mod( vLineDistance, totalSize ) > dashSize ) {
		discard;
	}
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,Lp=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#if defined ( USE_ENVMAP ) || defined ( USE_SKINNING )
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinbase_vertex>
		#include <skinnormal_vertex>
		#include <defaultnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <fog_vertex>
}`,Ip=`uniform vec3 diffuse;
uniform float opacity;
#ifndef FLAT_SHADED
	varying vec3 vNormal;
#endif
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		reflectedLight.indirectDiffuse += lightMapTexel.rgb * lightMapIntensity * RECIPROCAL_PI;
	#else
		reflectedLight.indirectDiffuse += vec3( 1.0 );
	#endif
	#include <aomap_fragment>
	reflectedLight.indirectDiffuse *= diffuseColor.rgb;
	vec3 outgoingLight = reflectedLight.indirectDiffuse;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Up=`#define LAMBERT
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Np=`#define LAMBERT
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <cube_uv_reflection_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_lambert_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_lambert_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Fp=`#define MATCAP
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <displacementmap_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
	vViewPosition = - mvPosition.xyz;
}`,Op=`#define MATCAP
uniform vec3 diffuse;
uniform float opacity;
uniform sampler2D matcap;
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	vec3 viewDir = normalize( vViewPosition );
	vec3 x = normalize( vec3( viewDir.z, 0.0, - viewDir.x ) );
	vec3 y = cross( viewDir, x );
	vec2 uv = vec2( dot( x, normal ), dot( y, normal ) ) * 0.495 + 0.5;
	#ifdef USE_MATCAP
		vec4 matcapColor = texture2D( matcap, uv );
	#else
		vec4 matcapColor = vec4( vec3( mix( 0.2, 0.8, uv.y ) ), 1.0 );
	#endif
	vec3 outgoingLight = diffuseColor.rgb * matcapColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,zp=`#define NORMAL
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	vViewPosition = - mvPosition.xyz;
#endif
}`,Bp=`#define NORMAL
uniform float opacity;
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <uv_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( 0.0, 0.0, 0.0, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	gl_FragColor = vec4( normalize( normal ) * 0.5 + 0.5, diffuseColor.a );
	#ifdef OPAQUE
		gl_FragColor.a = 1.0;
	#endif
}`,kp=`#define PHONG
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Vp=`#define PHONG
uniform vec3 diffuse;
uniform vec3 emissive;
uniform vec3 specular;
uniform float shininess;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <cube_uv_reflection_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_phong_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_phong_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + reflectedLight.directSpecular + reflectedLight.indirectSpecular + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Gp=`#define STANDARD
varying vec3 vViewPosition;
#ifdef USE_TRANSMISSION
	varying vec3 vWorldPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
#ifdef USE_TRANSMISSION
	vWorldPosition = worldPosition.xyz;
#endif
}`,Hp=`#define STANDARD
#ifdef PHYSICAL
	#define IOR
	#define USE_SPECULAR
#endif
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float roughness;
uniform float metalness;
uniform float opacity;
#ifdef IOR
	uniform float ior;
#endif
#ifdef USE_SPECULAR
	uniform float specularIntensity;
	uniform vec3 specularColor;
	#ifdef USE_SPECULAR_COLORMAP
		uniform sampler2D specularColorMap;
	#endif
	#ifdef USE_SPECULAR_INTENSITYMAP
		uniform sampler2D specularIntensityMap;
	#endif
#endif
#ifdef USE_CLEARCOAT
	uniform float clearcoat;
	uniform float clearcoatRoughness;
#endif
#ifdef USE_DISPERSION
	uniform float dispersion;
#endif
#ifdef USE_IRIDESCENCE
	uniform float iridescence;
	uniform float iridescenceIOR;
	uniform float iridescenceThicknessMinimum;
	uniform float iridescenceThicknessMaximum;
#endif
#ifdef USE_SHEEN
	uniform vec3 sheenColor;
	uniform float sheenRoughness;
	#ifdef USE_SHEEN_COLORMAP
		uniform sampler2D sheenColorMap;
	#endif
	#ifdef USE_SHEEN_ROUGHNESSMAP
		uniform sampler2D sheenRoughnessMap;
	#endif
#endif
#ifdef USE_ANISOTROPY
	uniform vec2 anisotropyVector;
	#ifdef USE_ANISOTROPYMAP
		uniform sampler2D anisotropyMap;
	#endif
#endif
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <iridescence_fragment>
#include <cube_uv_reflection_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_physical_pars_fragment>
#include <transmission_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <clearcoat_pars_fragment>
#include <iridescence_pars_fragment>
#include <roughnessmap_pars_fragment>
#include <metalnessmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <roughnessmap_fragment>
	#include <metalnessmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <clearcoat_normal_fragment_begin>
	#include <clearcoat_normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_physical_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 totalDiffuse = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
	vec3 totalSpecular = reflectedLight.directSpecular + reflectedLight.indirectSpecular;
	#include <transmission_fragment>
	vec3 outgoingLight = totalDiffuse + totalSpecular + totalEmissiveRadiance;
	#ifdef USE_SHEEN
 
		outgoingLight = outgoingLight + sheenSpecularDirect + sheenSpecularIndirect;
 
 	#endif
	#ifdef USE_CLEARCOAT
		float dotNVcc = saturate( dot( geometryClearcoatNormal, geometryViewDir ) );
		vec3 Fcc = F_Schlick( material.clearcoatF0, material.clearcoatF90, dotNVcc );
		outgoingLight = outgoingLight * ( 1.0 - material.clearcoat * Fcc ) + ( clearcoatSpecularDirect + clearcoatSpecularIndirect ) * material.clearcoat;
	#endif
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Wp=`#define TOON
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Xp=`#define TOON
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <gradientmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_toon_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_toon_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,qp=`uniform float size;
uniform float scale;
#include <common>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
#ifdef USE_POINTS_UV
	varying vec2 vUv;
	uniform mat3 uvTransform;
#endif
void main() {
	#ifdef USE_POINTS_UV
		vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	#endif
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	gl_PointSize = size;
	#ifdef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) gl_PointSize *= ( scale / - mvPosition.z );
	#endif
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <fog_vertex>
}`,Yp=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <color_pars_fragment>
#include <map_particle_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_particle_fragment>
	#include <color_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,jp=`#include <common>
#include <batching_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <shadowmap_pars_vertex>
void main() {
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Zp=`uniform vec3 color;
uniform float opacity;
#include <common>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <logdepthbuf_pars_fragment>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	gl_FragColor = vec4( color, opacity * ( 1.0 - getShadowMask() ) );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,Kp=`uniform float rotation;
uniform vec2 center;
#include <common>
#include <uv_pars_vertex>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	vec4 mvPosition = modelViewMatrix[ 3 ];
	vec2 scale = vec2( length( modelMatrix[ 0 ].xyz ), length( modelMatrix[ 1 ].xyz ) );
	#ifndef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) scale *= - mvPosition.z;
	#endif
	vec2 alignedPosition = ( position.xy - ( center - vec2( 0.5 ) ) ) * scale;
	vec2 rotatedPosition;
	rotatedPosition.x = cos( rotation ) * alignedPosition.x - sin( rotation ) * alignedPosition.y;
	rotatedPosition.y = sin( rotation ) * alignedPosition.x + cos( rotation ) * alignedPosition.y;
	mvPosition.xy += rotatedPosition;
	gl_Position = projectionMatrix * mvPosition;
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,Jp=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,pe={alphahash_fragment:v1,alphahash_pars_fragment:M1,alphamap_fragment:y1,alphamap_pars_fragment:S1,alphatest_fragment:b1,alphatest_pars_fragment:w1,aomap_fragment:E1,aomap_pars_fragment:T1,batching_pars_vertex:A1,batching_vertex:C1,begin_vertex:R1,beginnormal_vertex:P1,bsdfs:D1,iridescence_fragment:L1,bumpmap_pars_fragment:I1,clipping_planes_fragment:U1,clipping_planes_pars_fragment:N1,clipping_planes_pars_vertex:F1,clipping_planes_vertex:O1,color_fragment:z1,color_pars_fragment:B1,color_pars_vertex:k1,color_vertex:V1,common:G1,cube_uv_reflection_fragment:H1,defaultnormal_vertex:W1,displacementmap_pars_vertex:X1,displacementmap_vertex:q1,emissivemap_fragment:Y1,emissivemap_pars_fragment:j1,colorspace_fragment:Z1,colorspace_pars_fragment:K1,envmap_fragment:J1,envmap_common_pars_fragment:$1,envmap_pars_fragment:Q1,envmap_pars_vertex:td,envmap_physical_pars_fragment:ud,envmap_vertex:ed,fog_vertex:nd,fog_pars_vertex:id,fog_fragment:sd,fog_pars_fragment:rd,gradientmap_pars_fragment:od,lightmap_pars_fragment:ad,lights_lambert_fragment:ld,lights_lambert_pars_fragment:cd,lights_pars_begin:hd,lights_toon_fragment:fd,lights_toon_pars_fragment:dd,lights_phong_fragment:pd,lights_phong_pars_fragment:md,lights_physical_fragment:gd,lights_physical_pars_fragment:xd,lights_fragment_begin:_d,lights_fragment_maps:vd,lights_fragment_end:Md,logdepthbuf_fragment:yd,logdepthbuf_pars_fragment:Sd,logdepthbuf_pars_vertex:bd,logdepthbuf_vertex:wd,map_fragment:Ed,map_pars_fragment:Td,map_particle_fragment:Ad,map_particle_pars_fragment:Cd,metalnessmap_fragment:Rd,metalnessmap_pars_fragment:Pd,morphinstance_vertex:Dd,morphcolor_vertex:Ld,morphnormal_vertex:Id,morphtarget_pars_vertex:Ud,morphtarget_vertex:Nd,normal_fragment_begin:Fd,normal_fragment_maps:Od,normal_pars_fragment:zd,normal_pars_vertex:Bd,normal_vertex:kd,normalmap_pars_fragment:Vd,clearcoat_normal_fragment_begin:Gd,clearcoat_normal_fragment_maps:Hd,clearcoat_pars_fragment:Wd,iridescence_pars_fragment:Xd,opaque_fragment:qd,packing:Yd,premultiplied_alpha_fragment:jd,project_vertex:Zd,dithering_fragment:Kd,dithering_pars_fragment:Jd,roughnessmap_fragment:$d,roughnessmap_pars_fragment:Qd,shadowmap_pars_fragment:tp,shadowmap_pars_vertex:ep,shadowmap_vertex:np,shadowmask_pars_fragment:ip,skinbase_vertex:sp,skinning_pars_vertex:rp,skinning_vertex:op,skinnormal_vertex:ap,specularmap_fragment:lp,specularmap_pars_fragment:cp,tonemapping_fragment:hp,tonemapping_pars_fragment:up,transmission_fragment:fp,transmission_pars_fragment:dp,uv_pars_fragment:pp,uv_pars_vertex:mp,uv_vertex:gp,worldpos_vertex:xp,background_vert:_p,background_frag:vp,backgroundCube_vert:Mp,backgroundCube_frag:yp,cube_vert:Sp,cube_frag:bp,depth_vert:wp,depth_frag:Ep,distance_vert:Tp,distance_frag:Ap,equirect_vert:Cp,equirect_frag:Rp,linedashed_vert:Pp,linedashed_frag:Dp,meshbasic_vert:Lp,meshbasic_frag:Ip,meshlambert_vert:Up,meshlambert_frag:Np,meshmatcap_vert:Fp,meshmatcap_frag:Op,meshnormal_vert:zp,meshnormal_frag:Bp,meshphong_vert:kp,meshphong_frag:Vp,meshphysical_vert:Gp,meshphysical_frag:Hp,meshtoon_vert:Wp,meshtoon_frag:Xp,points_vert:qp,points_frag:Yp,shadow_vert:jp,shadow_frag:Zp,sprite_vert:Kp,sprite_frag:Jp},Wt={common:{diffuse:{value:new oe(16777215)},opacity:{value:1},map:{value:null},mapTransform:{value:new de},alphaMap:{value:null},alphaMapTransform:{value:new de},alphaTest:{value:0}},specularmap:{specularMap:{value:null},specularMapTransform:{value:new de}},envmap:{envMap:{value:null},envMapRotation:{value:new de},flipEnvMap:{value:-1},reflectivity:{value:1},ior:{value:1.5},refractionRatio:{value:.98},dfgLUT:{value:null}},aomap:{aoMap:{value:null},aoMapIntensity:{value:1},aoMapTransform:{value:new de}},lightmap:{lightMap:{value:null},lightMapIntensity:{value:1},lightMapTransform:{value:new de}},bumpmap:{bumpMap:{value:null},bumpMapTransform:{value:new de},bumpScale:{value:1}},normalmap:{normalMap:{value:null},normalMapTransform:{value:new de},normalScale:{value:new Tt(1,1)}},displacementmap:{displacementMap:{value:null},displacementMapTransform:{value:new de},displacementScale:{value:1},displacementBias:{value:0}},emissivemap:{emissiveMap:{value:null},emissiveMapTransform:{value:new de}},metalnessmap:{metalnessMap:{value:null},metalnessMapTransform:{value:new de}},roughnessmap:{roughnessMap:{value:null},roughnessMapTransform:{value:new de}},gradientmap:{gradientMap:{value:null}},fog:{fogDensity:{value:25e-5},fogNear:{value:1},fogFar:{value:2e3},fogColor:{value:new oe(16777215)}},lights:{ambientLightColor:{value:[]},lightProbe:{value:[]},directionalLights:{value:[],properties:{direction:{},color:{}}},directionalLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},directionalShadowMatrix:{value:[]},spotLights:{value:[],properties:{color:{},position:{},direction:{},distance:{},coneCos:{},penumbraCos:{},decay:{}}},spotLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},spotLightMap:{value:[]},spotLightMatrix:{value:[]},pointLights:{value:[],properties:{color:{},position:{},decay:{},distance:{}}},pointLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{},shadowCameraNear:{},shadowCameraFar:{}}},pointShadowMatrix:{value:[]},hemisphereLights:{value:[],properties:{direction:{},skyColor:{},groundColor:{}}},rectAreaLights:{value:[],properties:{color:{},position:{},width:{},height:{}}},ltc_1:{value:null},ltc_2:{value:null}},points:{diffuse:{value:new oe(16777215)},opacity:{value:1},size:{value:1},scale:{value:1},map:{value:null},alphaMap:{value:null},alphaMapTransform:{value:new de},alphaTest:{value:0},uvTransform:{value:new de}},sprite:{diffuse:{value:new oe(16777215)},opacity:{value:1},center:{value:new Tt(.5,.5)},rotation:{value:0},map:{value:null},mapTransform:{value:new de},alphaMap:{value:null},alphaMapTransform:{value:new de},alphaTest:{value:0}}},Zn={basic:{uniforms:mn([Wt.common,Wt.specularmap,Wt.envmap,Wt.aomap,Wt.lightmap,Wt.fog]),vertexShader:pe.meshbasic_vert,fragmentShader:pe.meshbasic_frag},lambert:{uniforms:mn([Wt.common,Wt.specularmap,Wt.envmap,Wt.aomap,Wt.lightmap,Wt.emissivemap,Wt.bumpmap,Wt.normalmap,Wt.displacementmap,Wt.fog,Wt.lights,{emissive:{value:new oe(0)},envMapIntensity:{value:1}}]),vertexShader:pe.meshlambert_vert,fragmentShader:pe.meshlambert_frag},phong:{uniforms:mn([Wt.common,Wt.specularmap,Wt.envmap,Wt.aomap,Wt.lightmap,Wt.emissivemap,Wt.bumpmap,Wt.normalmap,Wt.displacementmap,Wt.fog,Wt.lights,{emissive:{value:new oe(0)},specular:{value:new oe(1118481)},shininess:{value:30},envMapIntensity:{value:1}}]),vertexShader:pe.meshphong_vert,fragmentShader:pe.meshphong_frag},standard:{uniforms:mn([Wt.common,Wt.envmap,Wt.aomap,Wt.lightmap,Wt.emissivemap,Wt.bumpmap,Wt.normalmap,Wt.displacementmap,Wt.roughnessmap,Wt.metalnessmap,Wt.fog,Wt.lights,{emissive:{value:new oe(0)},roughness:{value:1},metalness:{value:0},envMapIntensity:{value:1}}]),vertexShader:pe.meshphysical_vert,fragmentShader:pe.meshphysical_frag},toon:{uniforms:mn([Wt.common,Wt.aomap,Wt.lightmap,Wt.emissivemap,Wt.bumpmap,Wt.normalmap,Wt.displacementmap,Wt.gradientmap,Wt.fog,Wt.lights,{emissive:{value:new oe(0)}}]),vertexShader:pe.meshtoon_vert,fragmentShader:pe.meshtoon_frag},matcap:{uniforms:mn([Wt.common,Wt.bumpmap,Wt.normalmap,Wt.displacementmap,Wt.fog,{matcap:{value:null}}]),vertexShader:pe.meshmatcap_vert,fragmentShader:pe.meshmatcap_frag},points:{uniforms:mn([Wt.points,Wt.fog]),vertexShader:pe.points_vert,fragmentShader:pe.points_frag},dashed:{uniforms:mn([Wt.common,Wt.fog,{scale:{value:1},dashSize:{value:1},totalSize:{value:2}}]),vertexShader:pe.linedashed_vert,fragmentShader:pe.linedashed_frag},depth:{uniforms:mn([Wt.common,Wt.displacementmap]),vertexShader:pe.depth_vert,fragmentShader:pe.depth_frag},normal:{uniforms:mn([Wt.common,Wt.bumpmap,Wt.normalmap,Wt.displacementmap,{opacity:{value:1}}]),vertexShader:pe.meshnormal_vert,fragmentShader:pe.meshnormal_frag},sprite:{uniforms:mn([Wt.sprite,Wt.fog]),vertexShader:pe.sprite_vert,fragmentShader:pe.sprite_frag},background:{uniforms:{uvTransform:{value:new de},t2D:{value:null},backgroundIntensity:{value:1}},vertexShader:pe.background_vert,fragmentShader:pe.background_frag},backgroundCube:{uniforms:{envMap:{value:null},flipEnvMap:{value:-1},backgroundBlurriness:{value:0},backgroundIntensity:{value:1},backgroundRotation:{value:new de}},vertexShader:pe.backgroundCube_vert,fragmentShader:pe.backgroundCube_frag},cube:{uniforms:{tCube:{value:null},tFlip:{value:-1},opacity:{value:1}},vertexShader:pe.cube_vert,fragmentShader:pe.cube_frag},equirect:{uniforms:{tEquirect:{value:null}},vertexShader:pe.equirect_vert,fragmentShader:pe.equirect_frag},distance:{uniforms:mn([Wt.common,Wt.displacementmap,{referencePosition:{value:new O},nearDistance:{value:1},farDistance:{value:1e3}}]),vertexShader:pe.distance_vert,fragmentShader:pe.distance_frag},shadow:{uniforms:mn([Wt.lights,Wt.fog,{color:{value:new oe(0)},opacity:{value:1}}]),vertexShader:pe.shadow_vert,fragmentShader:pe.shadow_frag}};Zn.physical={uniforms:mn([Zn.standard.uniforms,{clearcoat:{value:0},clearcoatMap:{value:null},clearcoatMapTransform:{value:new de},clearcoatNormalMap:{value:null},clearcoatNormalMapTransform:{value:new de},clearcoatNormalScale:{value:new Tt(1,1)},clearcoatRoughness:{value:0},clearcoatRoughnessMap:{value:null},clearcoatRoughnessMapTransform:{value:new de},dispersion:{value:0},iridescence:{value:0},iridescenceMap:{value:null},iridescenceMapTransform:{value:new de},iridescenceIOR:{value:1.3},iridescenceThicknessMinimum:{value:100},iridescenceThicknessMaximum:{value:400},iridescenceThicknessMap:{value:null},iridescenceThicknessMapTransform:{value:new de},sheen:{value:0},sheenColor:{value:new oe(0)},sheenColorMap:{value:null},sheenColorMapTransform:{value:new de},sheenRoughness:{value:1},sheenRoughnessMap:{value:null},sheenRoughnessMapTransform:{value:new de},transmission:{value:0},transmissionMap:{value:null},transmissionMapTransform:{value:new de},transmissionSamplerSize:{value:new Tt},transmissionSamplerMap:{value:null},thickness:{value:0},thicknessMap:{value:null},thicknessMapTransform:{value:new de},attenuationDistance:{value:0},attenuationColor:{value:new oe(0)},specularColor:{value:new oe(1,1,1)},specularColorMap:{value:null},specularColorMapTransform:{value:new de},specularIntensity:{value:1},specularIntensityMap:{value:null},specularIntensityMapTransform:{value:new de},anisotropyVector:{value:new Tt},anisotropyMap:{value:null},anisotropyMapTransform:{value:new de}}]),vertexShader:pe.meshphysical_vert,fragmentShader:pe.meshphysical_frag};const lo={r:0,b:0,g:0},Wi=new ni,$p=new Ee;function Qp(i,t,e,n,s,r){const o=new oe(0);let a=s===!0?0:1,l,c,h=null,f=0,u=null;function d(_){let M=_.isScene===!0?_.background:null;if(M&&M.isTexture){const y=_.backgroundBlurriness>0;M=t.get(M,y)}return M}function g(_){let M=!1;const y=d(_);y===null?p(o,a):y&&y.isColor&&(p(y,1),M=!0);const T=i.xr.getEnvironmentBlendMode();T==="additive"?e.buffers.color.setClear(0,0,0,1,r):T==="alpha-blend"&&e.buffers.color.setClear(0,0,0,0,r),(i.autoClear||M)&&(e.buffers.depth.setTest(!0),e.buffers.depth.setMask(!0),e.buffers.color.setMask(!0),i.clear(i.autoClearColor,i.autoClearDepth,i.autoClearStencil))}function x(_,M){const y=d(M);y&&(y.isCubeTexture||y.mapping===Bo)?(c===void 0&&(c=new xe(new nn(1,1,1),new fn({name:"BackgroundCubeMaterial",uniforms:Xs(Zn.backgroundCube.uniforms),vertexShader:Zn.backgroundCube.vertexShader,fragmentShader:Zn.backgroundCube.fragmentShader,side:vn,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),c.geometry.deleteAttribute("normal"),c.geometry.deleteAttribute("uv"),c.onBeforeRender=function(T,A,C){this.matrixWorld.copyPosition(C.matrixWorld)},Object.defineProperty(c.material,"envMap",{get:function(){return this.uniforms.envMap.value}}),n.update(c)),Wi.copy(M.backgroundRotation),Wi.x*=-1,Wi.y*=-1,Wi.z*=-1,y.isCubeTexture&&y.isRenderTargetTexture===!1&&(Wi.y*=-1,Wi.z*=-1),c.material.uniforms.envMap.value=y,c.material.uniforms.flipEnvMap.value=y.isCubeTexture&&y.isRenderTargetTexture===!1?-1:1,c.material.uniforms.backgroundBlurriness.value=M.backgroundBlurriness,c.material.uniforms.backgroundIntensity.value=M.backgroundIntensity,c.material.uniforms.backgroundRotation.value.setFromMatrix4($p.makeRotationFromEuler(Wi)),c.material.toneMapped=ye.getTransfer(y.colorSpace)!==we,(h!==y||f!==y.version||u!==i.toneMapping)&&(c.material.needsUpdate=!0,h=y,f=y.version,u=i.toneMapping),c.layers.enableAll(),_.unshift(c,c.geometry,c.material,0,0,null)):y&&y.isTexture&&(l===void 0&&(l=new xe(new Un(2,2),new fn({name:"BackgroundMaterial",uniforms:Xs(Zn.background.uniforms),vertexShader:Zn.background.vertexShader,fragmentShader:Zn.background.fragmentShader,side:Oi,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),l.geometry.deleteAttribute("normal"),Object.defineProperty(l.material,"map",{get:function(){return this.uniforms.t2D.value}}),n.update(l)),l.material.uniforms.t2D.value=y,l.material.uniforms.backgroundIntensity.value=M.backgroundIntensity,l.material.toneMapped=ye.getTransfer(y.colorSpace)!==we,y.matrixAutoUpdate===!0&&y.updateMatrix(),l.material.uniforms.uvTransform.value.copy(y.matrix),(h!==y||f!==y.version||u!==i.toneMapping)&&(l.material.needsUpdate=!0,h=y,f=y.version,u=i.toneMapping),l.layers.enableAll(),_.unshift(l,l.geometry,l.material,0,0,null))}function p(_,M){_.getRGB(lo,Ph(i)),e.buffers.color.setClear(lo.r,lo.g,lo.b,M,r)}function m(){c!==void 0&&(c.geometry.dispose(),c.material.dispose(),c=void 0),l!==void 0&&(l.geometry.dispose(),l.material.dispose(),l=void 0)}return{getClearColor:function(){return o},setClearColor:function(_,M=1){o.set(_),a=M,p(o,a)},getClearAlpha:function(){return a},setClearAlpha:function(_){a=_,p(o,a)},render:g,addToRenderList:x,dispose:m}}function t2(i,t){const e=i.getParameter(i.MAX_VERTEX_ATTRIBS),n={},s=u(null);let r=s,o=!1;function a(P,D,k,V,N){let I=!1;const U=f(P,V,k,D);r!==U&&(r=U,c(r.object)),I=d(P,V,k,N),I&&g(P,V,k,N),N!==null&&t.update(N,i.ELEMENT_ARRAY_BUFFER),(I||o)&&(o=!1,y(P,D,k,V),N!==null&&i.bindBuffer(i.ELEMENT_ARRAY_BUFFER,t.get(N).buffer))}function l(){return i.createVertexArray()}function c(P){return i.bindVertexArray(P)}function h(P){return i.deleteVertexArray(P)}function f(P,D,k,V){const N=V.wireframe===!0;let I=n[D.id];I===void 0&&(I={},n[D.id]=I);const U=P.isInstancedMesh===!0?P.id:0;let W=I[U];W===void 0&&(W={},I[U]=W);let K=W[k.id];K===void 0&&(K={},W[k.id]=K);let j=K[N];return j===void 0&&(j=u(l()),K[N]=j),j}function u(P){const D=[],k=[],V=[];for(let N=0;N<e;N++)D[N]=0,k[N]=0,V[N]=0;return{geometry:null,program:null,wireframe:!1,newAttributes:D,enabledAttributes:k,attributeDivisors:V,object:P,attributes:{},index:null}}function d(P,D,k,V){const N=r.attributes,I=D.attributes;let U=0;const W=k.getAttributes();for(const K in W)if(W[K].location>=0){const ut=N[K];let xt=I[K];if(xt===void 0&&(K==="instanceMatrix"&&P.instanceMatrix&&(xt=P.instanceMatrix),K==="instanceColor"&&P.instanceColor&&(xt=P.instanceColor)),ut===void 0||ut.attribute!==xt||xt&&ut.data!==xt.data)return!0;U++}return r.attributesNum!==U||r.index!==V}function g(P,D,k,V){const N={},I=D.attributes;let U=0;const W=k.getAttributes();for(const K in W)if(W[K].location>=0){let ut=I[K];ut===void 0&&(K==="instanceMatrix"&&P.instanceMatrix&&(ut=P.instanceMatrix),K==="instanceColor"&&P.instanceColor&&(ut=P.instanceColor));const xt={};xt.attribute=ut,ut&&ut.data&&(xt.data=ut.data),N[K]=xt,U++}r.attributes=N,r.attributesNum=U,r.index=V}function x(){const P=r.newAttributes;for(let D=0,k=P.length;D<k;D++)P[D]=0}function p(P){m(P,0)}function m(P,D){const k=r.newAttributes,V=r.enabledAttributes,N=r.attributeDivisors;k[P]=1,V[P]===0&&(i.enableVertexAttribArray(P),V[P]=1),N[P]!==D&&(i.vertexAttribDivisor(P,D),N[P]=D)}function _(){const P=r.newAttributes,D=r.enabledAttributes;for(let k=0,V=D.length;k<V;k++)D[k]!==P[k]&&(i.disableVertexAttribArray(k),D[k]=0)}function M(P,D,k,V,N,I,U){U===!0?i.vertexAttribIPointer(P,D,k,N,I):i.vertexAttribPointer(P,D,k,V,N,I)}function y(P,D,k,V){x();const N=V.attributes,I=k.getAttributes(),U=D.defaultAttributeValues;for(const W in I){const K=I[W];if(K.location>=0){let j=N[W];if(j===void 0&&(W==="instanceMatrix"&&P.instanceMatrix&&(j=P.instanceMatrix),W==="instanceColor"&&P.instanceColor&&(j=P.instanceColor)),j!==void 0){const ut=j.normalized,xt=j.itemSize,Ct=t.get(j);if(Ct===void 0)continue;const Lt=Ct.buffer,Yt=Ct.type,ot=Ct.bytesPerElement,pt=Yt===i.INT||Yt===i.UNSIGNED_INT||j.gpuType===V0;if(j.isInterleavedBufferAttribute){const vt=j.data,Ut=vt.stride,q=j.offset;if(vt.isInstancedInterleavedBuffer){for(let H=0;H<K.locationSize;H++)m(K.location+H,vt.meshPerAttribute);P.isInstancedMesh!==!0&&V._maxInstanceCount===void 0&&(V._maxInstanceCount=vt.meshPerAttribute*vt.count)}else for(let H=0;H<K.locationSize;H++)p(K.location+H);i.bindBuffer(i.ARRAY_BUFFER,Lt);for(let H=0;H<K.locationSize;H++)M(K.location+H,xt/K.locationSize,Yt,ut,Ut*ot,(q+xt/K.locationSize*H)*ot,pt)}else{if(j.isInstancedBufferAttribute){for(let vt=0;vt<K.locationSize;vt++)m(K.location+vt,j.meshPerAttribute);P.isInstancedMesh!==!0&&V._maxInstanceCount===void 0&&(V._maxInstanceCount=j.meshPerAttribute*j.count)}else for(let vt=0;vt<K.locationSize;vt++)p(K.location+vt);i.bindBuffer(i.ARRAY_BUFFER,Lt);for(let vt=0;vt<K.locationSize;vt++)M(K.location+vt,xt/K.locationSize,Yt,ut,xt*ot,xt/K.locationSize*vt*ot,pt)}}else if(U!==void 0){const ut=U[W];if(ut!==void 0)switch(ut.length){case 2:i.vertexAttrib2fv(K.location,ut);break;case 3:i.vertexAttrib3fv(K.location,ut);break;case 4:i.vertexAttrib4fv(K.location,ut);break;default:i.vertexAttrib1fv(K.location,ut)}}}}_()}function T(){b();for(const P in n){const D=n[P];for(const k in D){const V=D[k];for(const N in V){const I=V[N];for(const U in I)h(I[U].object),delete I[U];delete V[N]}}delete n[P]}}function A(P){if(n[P.id]===void 0)return;const D=n[P.id];for(const k in D){const V=D[k];for(const N in V){const I=V[N];for(const U in I)h(I[U].object),delete I[U];delete V[N]}}delete n[P.id]}function C(P){for(const D in n){const k=n[D];for(const V in k){const N=k[V];if(N[P.id]===void 0)continue;const I=N[P.id];for(const U in I)h(I[U].object),delete I[U];delete N[P.id]}}}function v(P){for(const D in n){const k=n[D],V=P.isInstancedMesh===!0?P.id:0,N=k[V];if(N!==void 0){for(const I in N){const U=N[I];for(const W in U)h(U[W].object),delete U[W];delete N[I]}delete k[V],Object.keys(k).length===0&&delete n[D]}}}function b(){F(),o=!0,r!==s&&(r=s,c(r.object))}function F(){s.geometry=null,s.program=null,s.wireframe=!1}return{setup:a,reset:b,resetDefaultState:F,dispose:T,releaseStatesOfGeometry:A,releaseStatesOfObject:v,releaseStatesOfProgram:C,initAttributes:x,enableAttribute:p,disableUnusedAttributes:_}}function e2(i,t,e){let n;function s(c){n=c}function r(c,h){i.drawArrays(n,c,h),e.update(h,n,1)}function o(c,h,f){f!==0&&(i.drawArraysInstanced(n,c,h,f),e.update(h,n,f))}function a(c,h,f){if(f===0)return;t.get("WEBGL_multi_draw").multiDrawArraysWEBGL(n,c,0,h,0,f);let d=0;for(let g=0;g<f;g++)d+=h[g];e.update(d,n,1)}function l(c,h,f,u){if(f===0)return;const d=t.get("WEBGL_multi_draw");if(d===null)for(let g=0;g<c.length;g++)o(c[g],h[g],u[g]);else{d.multiDrawArraysInstancedWEBGL(n,c,0,h,0,u,0,f);let g=0;for(let x=0;x<f;x++)g+=h[x]*u[x];e.update(g,n,1)}}this.setMode=s,this.render=r,this.renderInstances=o,this.renderMultiDraw=a,this.renderMultiDrawInstances=l}function n2(i,t,e,n){let s;function r(){if(s!==void 0)return s;if(t.has("EXT_texture_filter_anisotropic")===!0){const C=t.get("EXT_texture_filter_anisotropic");s=i.getParameter(C.MAX_TEXTURE_MAX_ANISOTROPY_EXT)}else s=0;return s}function o(C){return!(C!==bn&&n.convert(C)!==i.getParameter(i.IMPLEMENTATION_COLOR_READ_FORMAT))}function a(C){const v=C===vi&&(t.has("EXT_color_buffer_half_float")||t.has("EXT_color_buffer_float"));return!(C!==Dn&&n.convert(C)!==i.getParameter(i.IMPLEMENTATION_COLOR_READ_TYPE)&&C!==Xn&&!v)}function l(C){if(C==="highp"){if(i.getShaderPrecisionFormat(i.VERTEX_SHADER,i.HIGH_FLOAT).precision>0&&i.getShaderPrecisionFormat(i.FRAGMENT_SHADER,i.HIGH_FLOAT).precision>0)return"highp";C="mediump"}return C==="mediump"&&i.getShaderPrecisionFormat(i.VERTEX_SHADER,i.MEDIUM_FLOAT).precision>0&&i.getShaderPrecisionFormat(i.FRAGMENT_SHADER,i.MEDIUM_FLOAT).precision>0?"mediump":"lowp"}let c=e.precision!==void 0?e.precision:"highp";const h=l(c);h!==c&&(le("WebGLRenderer:",c,"not supported, using",h,"instead."),c=h);const f=e.logarithmicDepthBuffer===!0,u=e.reversedDepthBuffer===!0&&t.has("EXT_clip_control"),d=i.getParameter(i.MAX_TEXTURE_IMAGE_UNITS),g=i.getParameter(i.MAX_VERTEX_TEXTURE_IMAGE_UNITS),x=i.getParameter(i.MAX_TEXTURE_SIZE),p=i.getParameter(i.MAX_CUBE_MAP_TEXTURE_SIZE),m=i.getParameter(i.MAX_VERTEX_ATTRIBS),_=i.getParameter(i.MAX_VERTEX_UNIFORM_VECTORS),M=i.getParameter(i.MAX_VARYING_VECTORS),y=i.getParameter(i.MAX_FRAGMENT_UNIFORM_VECTORS),T=i.getParameter(i.MAX_SAMPLES),A=i.getParameter(i.SAMPLES);return{isWebGL2:!0,getMaxAnisotropy:r,getMaxPrecision:l,textureFormatReadable:o,textureTypeReadable:a,precision:c,logarithmicDepthBuffer:f,reversedDepthBuffer:u,maxTextures:d,maxVertexTextures:g,maxTextureSize:x,maxCubemapSize:p,maxAttributes:m,maxVertexUniforms:_,maxVaryings:M,maxFragmentUniforms:y,maxSamples:T,samples:A}}function i2(i){const t=this;let e=null,n=0,s=!1,r=!1;const o=new Pi,a=new de,l={value:null,needsUpdate:!1};this.uniform=l,this.numPlanes=0,this.numIntersection=0,this.init=function(f,u){const d=f.length!==0||u||n!==0||s;return s=u,n=f.length,d},this.beginShadows=function(){r=!0,h(null)},this.endShadows=function(){r=!1},this.setGlobalState=function(f,u){e=h(f,u,0)},this.setState=function(f,u,d){const g=f.clippingPlanes,x=f.clipIntersection,p=f.clipShadows,m=i.get(f);if(!s||g===null||g.length===0||r&&!p)r?h(null):c();else{const _=r?0:n,M=_*4;let y=m.clippingState||null;l.value=y,y=h(g,u,M,d);for(let T=0;T!==M;++T)y[T]=e[T];m.clippingState=y,this.numIntersection=x?this.numPlanes:0,this.numPlanes+=_}};function c(){l.value!==e&&(l.value=e,l.needsUpdate=n>0),t.numPlanes=n,t.numIntersection=0}function h(f,u,d,g){const x=f!==null?f.length:0;let p=null;if(x!==0){if(p=l.value,g!==!0||p===null){const m=d+x*4,_=u.matrixWorldInverse;a.getNormalMatrix(_),(p===null||p.length<m)&&(p=new Float32Array(m));for(let M=0,y=d;M!==x;++M,y+=4)o.copy(f[M]).applyMatrix4(_,a),o.normal.toArray(p,y),p[y+3]=o.constant}l.value=p,l.needsUpdate=!0}return t.numPlanes=x,t.numIntersection=0,p}}const Ui=4,nc=[.125,.215,.35,.446,.526,.582],ji=20,s2=256,nr=new sl,ic=new oe;let wa=null,Ea=0,Ta=0,Aa=!1;const r2=new O;class sc{constructor(t){this._renderer=t,this._pingPongRenderTarget=null,this._lodMax=0,this._cubeSize=0,this._sizeLods=[],this._sigmas=[],this._lodMeshes=[],this._backgroundBox=null,this._cubemapMaterial=null,this._equirectMaterial=null,this._blurMaterial=null,this._ggxMaterial=null}fromScene(t,e=0,n=.1,s=100,r={}){const{size:o=256,position:a=r2}=r;wa=this._renderer.getRenderTarget(),Ea=this._renderer.getActiveCubeFace(),Ta=this._renderer.getActiveMipmapLevel(),Aa=this._renderer.xr.enabled,this._renderer.xr.enabled=!1,this._setSize(o);const l=this._allocateTargets();return l.depthBuffer=!0,this._sceneToCubeUV(t,n,s,l,a),e>0&&this._blur(l,0,0,e),this._applyPMREM(l),this._cleanup(l),l}fromEquirectangular(t,e=null){return this._fromTexture(t,e)}fromCubemap(t,e=null){return this._fromTexture(t,e)}compileCubemapShader(){this._cubemapMaterial===null&&(this._cubemapMaterial=ac(),this._compileMaterial(this._cubemapMaterial))}compileEquirectangularShader(){this._equirectMaterial===null&&(this._equirectMaterial=oc(),this._compileMaterial(this._equirectMaterial))}dispose(){this._dispose(),this._cubemapMaterial!==null&&this._cubemapMaterial.dispose(),this._equirectMaterial!==null&&this._equirectMaterial.dispose(),this._backgroundBox!==null&&(this._backgroundBox.geometry.dispose(),this._backgroundBox.material.dispose())}_setSize(t){this._lodMax=Math.floor(Math.log2(t)),this._cubeSize=Math.pow(2,this._lodMax)}_dispose(){this._blurMaterial!==null&&this._blurMaterial.dispose(),this._ggxMaterial!==null&&this._ggxMaterial.dispose(),this._pingPongRenderTarget!==null&&this._pingPongRenderTarget.dispose();for(let t=0;t<this._lodMeshes.length;t++)this._lodMeshes[t].geometry.dispose()}_cleanup(t){this._renderer.setRenderTarget(wa,Ea,Ta),this._renderer.xr.enabled=Aa,t.scissorTest=!1,bs(t,0,0,t.width,t.height)}_fromTexture(t,e){t.mapping===Qi||t.mapping===Fs?this._setSize(t.image.length===0?16:t.image[0].width||t.image[0].image.width):this._setSize(t.image.width/4),wa=this._renderer.getRenderTarget(),Ea=this._renderer.getActiveCubeFace(),Ta=this._renderer.getActiveMipmapLevel(),Aa=this._renderer.xr.enabled,this._renderer.xr.enabled=!1;const n=e||this._allocateTargets();return this._textureToCubeUV(t,n),this._applyPMREM(n),this._cleanup(n),n}_allocateTargets(){const t=3*Math.max(this._cubeSize,112),e=4*this._cubeSize,n={magFilter:Ke,minFilter:Ke,generateMipmaps:!1,type:vi,format:bn,colorSpace:zs,depthBuffer:!1},s=rc(t,e,n);if(this._pingPongRenderTarget===null||this._pingPongRenderTarget.width!==t||this._pingPongRenderTarget.height!==e){this._pingPongRenderTarget!==null&&this._dispose(),this._pingPongRenderTarget=rc(t,e,n);const{_lodMax:r}=this;({lodMeshes:this._lodMeshes,sizeLods:this._sizeLods,sigmas:this._sigmas}=o2(r)),this._blurMaterial=l2(r,t,e),this._ggxMaterial=a2(r,t,e)}return s}_compileMaterial(t){const e=new xe(new _e,t);this._renderer.compile(e,nr)}_sceneToCubeUV(t,e,n,s,r){const l=new Rn(90,1,e,n),c=[1,-1,1,1,1,1],h=[1,1,1,-1,-1,-1],f=this._renderer,u=f.autoClear,d=f.toneMapping;f.getClearColor(ic),f.toneMapping=Qn,f.autoClear=!1,f.state.buffers.depth.getReversed()&&(f.setRenderTarget(s),f.clearDepth(),f.setRenderTarget(null)),this._backgroundBox===null&&(this._backgroundBox=new xe(new nn,new Bs({name:"PMREM.Background",side:vn,depthWrite:!1,depthTest:!1})));const x=this._backgroundBox,p=x.material;let m=!1;const _=t.background;_?_.isColor&&(p.color.copy(_),t.background=null,m=!0):(p.color.copy(ic),m=!0);for(let M=0;M<6;M++){const y=M%3;y===0?(l.up.set(0,c[M],0),l.position.set(r.x,r.y,r.z),l.lookAt(r.x+h[M],r.y,r.z)):y===1?(l.up.set(0,0,c[M]),l.position.set(r.x,r.y,r.z),l.lookAt(r.x,r.y+h[M],r.z)):(l.up.set(0,c[M],0),l.position.set(r.x,r.y,r.z),l.lookAt(r.x,r.y,r.z+h[M]));const T=this._cubeSize;bs(s,y*T,M>2?T:0,T,T),f.setRenderTarget(s),m&&f.render(x,l),f.render(t,l)}f.toneMapping=d,f.autoClear=u,t.background=_}_textureToCubeUV(t,e){const n=this._renderer,s=t.mapping===Qi||t.mapping===Fs;s?(this._cubemapMaterial===null&&(this._cubemapMaterial=ac()),this._cubemapMaterial.uniforms.flipEnvMap.value=t.isRenderTargetTexture===!1?-1:1):this._equirectMaterial===null&&(this._equirectMaterial=oc());const r=s?this._cubemapMaterial:this._equirectMaterial,o=this._lodMeshes[0];o.material=r;const a=r.uniforms;a.envMap.value=t;const l=this._cubeSize;bs(e,0,0,3*l,2*l),n.setRenderTarget(e),n.render(o,nr)}_applyPMREM(t){const e=this._renderer,n=e.autoClear;e.autoClear=!1;const s=this._lodMeshes.length;for(let r=1;r<s;r++)this._applyGGXFilter(t,r-1,r);e.autoClear=n}_applyGGXFilter(t,e,n){const s=this._renderer,r=this._pingPongRenderTarget,o=this._ggxMaterial,a=this._lodMeshes[n];a.material=o;const l=o.uniforms,c=n/(this._lodMeshes.length-1),h=e/(this._lodMeshes.length-1),f=Math.sqrt(c*c-h*h),u=0+c*1.25,d=f*u,{_lodMax:g}=this,x=this._sizeLods[n],p=3*x*(n>g-Ui?n-g+Ui:0),m=4*(this._cubeSize-x);l.envMap.value=t.texture,l.roughness.value=d,l.mipInt.value=g-e,bs(r,p,m,3*x,2*x),s.setRenderTarget(r),s.render(a,nr),l.envMap.value=r.texture,l.roughness.value=0,l.mipInt.value=g-n,bs(t,p,m,3*x,2*x),s.setRenderTarget(t),s.render(a,nr)}_blur(t,e,n,s,r){const o=this._pingPongRenderTarget;this._halfBlur(t,o,e,n,s,"latitudinal",r),this._halfBlur(o,t,n,n,s,"longitudinal",r)}_halfBlur(t,e,n,s,r,o,a){const l=this._renderer,c=this._blurMaterial;o!=="latitudinal"&&o!=="longitudinal"&&Me("blur direction must be either latitudinal or longitudinal!");const h=3,f=this._lodMeshes[s];f.material=c;const u=c.uniforms,d=this._sizeLods[n]-1,g=isFinite(r)?Math.PI/(2*d):2*Math.PI/(2*ji-1),x=r/g,p=isFinite(r)?1+Math.floor(h*x):ji;p>ji&&le(`sigmaRadians, ${r}, is too large and will clip, as it requested ${p} samples when the maximum is set to ${ji}`);const m=[];let _=0;for(let C=0;C<ji;++C){const v=C/x,b=Math.exp(-v*v/2);m.push(b),C===0?_+=b:C<p&&(_+=2*b)}for(let C=0;C<m.length;C++)m[C]=m[C]/_;u.envMap.value=t.texture,u.samples.value=p,u.weights.value=m,u.latitudinal.value=o==="latitudinal",a&&(u.poleAxis.value=a);const{_lodMax:M}=this;u.dTheta.value=g,u.mipInt.value=M-n;const y=this._sizeLods[s],T=3*y*(s>M-Ui?s-M+Ui:0),A=4*(this._cubeSize-y);bs(e,T,A,3*y,2*y),l.setRenderTarget(e),l.render(f,nr)}}function o2(i){const t=[],e=[],n=[];let s=i;const r=i-Ui+1+nc.length;for(let o=0;o<r;o++){const a=Math.pow(2,s);t.push(a);let l=1/a;o>i-Ui?l=nc[o-i+Ui-1]:o===0&&(l=0),e.push(l);const c=1/(a-2),h=-c,f=1+c,u=[h,h,f,h,f,f,h,h,f,f,h,f],d=6,g=6,x=3,p=2,m=1,_=new Float32Array(x*g*d),M=new Float32Array(p*g*d),y=new Float32Array(m*g*d);for(let A=0;A<d;A++){const C=A%3*2/3-1,v=A>2?0:-1,b=[C,v,0,C+2/3,v,0,C+2/3,v+1,0,C,v,0,C+2/3,v+1,0,C,v+1,0];_.set(b,x*g*A),M.set(u,p*g*A);const F=[A,A,A,A,A,A];y.set(F,m*g*A)}const T=new _e;T.setAttribute("position",new wn(_,x)),T.setAttribute("uv",new wn(M,p)),T.setAttribute("faceIndex",new wn(y,m)),n.push(new xe(T,null)),s>Ui&&s--}return{lodMeshes:n,sizeLods:t,sigmas:e}}function rc(i,t,e){const n=new ti(i,t,e);return n.texture.mapping=Bo,n.texture.name="PMREM.cubeUv",n.scissorTest=!0,n}function bs(i,t,e,n,s){i.viewport.set(t,e,n,s),i.scissor.set(t,e,n,s)}function a2(i,t,e){return new fn({name:"PMREMGGXConvolution",defines:{GGX_SAMPLES:s2,CUBEUV_TEXEL_WIDTH:1/t,CUBEUV_TEXEL_HEIGHT:1/e,CUBEUV_MAX_MIP:`${i}.0`},uniforms:{envMap:{value:null},roughness:{value:0},mipInt:{value:0}},vertexShader:Ho(),fragmentShader:`

			precision highp float;
			precision highp int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;
			uniform float roughness;
			uniform float mipInt;

			#define ENVMAP_TYPE_CUBE_UV
			#include <cube_uv_reflection_fragment>

			#define PI 3.14159265359

			// Van der Corput radical inverse
			float radicalInverse_VdC(uint bits) {
				bits = (bits << 16u) | (bits >> 16u);
				bits = ((bits & 0x55555555u) << 1u) | ((bits & 0xAAAAAAAAu) >> 1u);
				bits = ((bits & 0x33333333u) << 2u) | ((bits & 0xCCCCCCCCu) >> 2u);
				bits = ((bits & 0x0F0F0F0Fu) << 4u) | ((bits & 0xF0F0F0F0u) >> 4u);
				bits = ((bits & 0x00FF00FFu) << 8u) | ((bits & 0xFF00FF00u) >> 8u);
				return float(bits) * 2.3283064365386963e-10; // / 0x100000000
			}

			// Hammersley sequence
			vec2 hammersley(uint i, uint N) {
				return vec2(float(i) / float(N), radicalInverse_VdC(i));
			}

			// GGX VNDF importance sampling (Eric Heitz 2018)
			// "Sampling the GGX Distribution of Visible Normals"
			// https://jcgt.org/published/0007/04/01/
			vec3 importanceSampleGGX_VNDF(vec2 Xi, vec3 V, float roughness) {
				float alpha = roughness * roughness;

				// Section 4.1: Orthonormal basis
				vec3 T1 = vec3(1.0, 0.0, 0.0);
				vec3 T2 = cross(V, T1);

				// Section 4.2: Parameterization of projected area
				float r = sqrt(Xi.x);
				float phi = 2.0 * PI * Xi.y;
				float t1 = r * cos(phi);
				float t2 = r * sin(phi);
				float s = 0.5 * (1.0 + V.z);
				t2 = (1.0 - s) * sqrt(1.0 - t1 * t1) + s * t2;

				// Section 4.3: Reprojection onto hemisphere
				vec3 Nh = t1 * T1 + t2 * T2 + sqrt(max(0.0, 1.0 - t1 * t1 - t2 * t2)) * V;

				// Section 3.4: Transform back to ellipsoid configuration
				return normalize(vec3(alpha * Nh.x, alpha * Nh.y, max(0.0, Nh.z)));
			}

			void main() {
				vec3 N = normalize(vOutputDirection);
				vec3 V = N; // Assume view direction equals normal for pre-filtering

				vec3 prefilteredColor = vec3(0.0);
				float totalWeight = 0.0;

				// For very low roughness, just sample the environment directly
				if (roughness < 0.001) {
					gl_FragColor = vec4(bilinearCubeUV(envMap, N, mipInt), 1.0);
					return;
				}

				// Tangent space basis for VNDF sampling
				vec3 up = abs(N.z) < 0.999 ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
				vec3 tangent = normalize(cross(up, N));
				vec3 bitangent = cross(N, tangent);

				for(uint i = 0u; i < uint(GGX_SAMPLES); i++) {
					vec2 Xi = hammersley(i, uint(GGX_SAMPLES));

					// For PMREM, V = N, so in tangent space V is always (0, 0, 1)
					vec3 H_tangent = importanceSampleGGX_VNDF(Xi, vec3(0.0, 0.0, 1.0), roughness);

					// Transform H back to world space
					vec3 H = normalize(tangent * H_tangent.x + bitangent * H_tangent.y + N * H_tangent.z);
					vec3 L = normalize(2.0 * dot(V, H) * H - V);

					float NdotL = max(dot(N, L), 0.0);

					if(NdotL > 0.0) {
						// Sample environment at fixed mip level
						// VNDF importance sampling handles the distribution filtering
						vec3 sampleColor = bilinearCubeUV(envMap, L, mipInt);

						// Weight by NdotL for the split-sum approximation
						// VNDF PDF naturally accounts for the visible microfacet distribution
						prefilteredColor += sampleColor * NdotL;
						totalWeight += NdotL;
					}
				}

				if (totalWeight > 0.0) {
					prefilteredColor = prefilteredColor / totalWeight;
				}

				gl_FragColor = vec4(prefilteredColor, 1.0);
			}
		`,blending:xi,depthTest:!1,depthWrite:!1})}function l2(i,t,e){const n=new Float32Array(ji),s=new O(0,1,0);return new fn({name:"SphericalGaussianBlur",defines:{n:ji,CUBEUV_TEXEL_WIDTH:1/t,CUBEUV_TEXEL_HEIGHT:1/e,CUBEUV_MAX_MIP:`${i}.0`},uniforms:{envMap:{value:null},samples:{value:1},weights:{value:n},latitudinal:{value:!1},dTheta:{value:0},mipInt:{value:0},poleAxis:{value:s}},vertexShader:Ho(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;
			uniform int samples;
			uniform float weights[ n ];
			uniform bool latitudinal;
			uniform float dTheta;
			uniform float mipInt;
			uniform vec3 poleAxis;

			#define ENVMAP_TYPE_CUBE_UV
			#include <cube_uv_reflection_fragment>

			vec3 getSample( float theta, vec3 axis ) {

				float cosTheta = cos( theta );
				// Rodrigues' axis-angle rotation
				vec3 sampleDirection = vOutputDirection * cosTheta
					+ cross( axis, vOutputDirection ) * sin( theta )
					+ axis * dot( axis, vOutputDirection ) * ( 1.0 - cosTheta );

				return bilinearCubeUV( envMap, sampleDirection, mipInt );

			}

			void main() {

				vec3 axis = latitudinal ? poleAxis : cross( poleAxis, vOutputDirection );

				if ( all( equal( axis, vec3( 0.0 ) ) ) ) {

					axis = vec3( vOutputDirection.z, 0.0, - vOutputDirection.x );

				}

				axis = normalize( axis );

				gl_FragColor = vec4( 0.0, 0.0, 0.0, 1.0 );
				gl_FragColor.rgb += weights[ 0 ] * getSample( 0.0, axis );

				for ( int i = 1; i < n; i++ ) {

					if ( i >= samples ) {

						break;

					}

					float theta = dTheta * float( i );
					gl_FragColor.rgb += weights[ i ] * getSample( -1.0 * theta, axis );
					gl_FragColor.rgb += weights[ i ] * getSample( theta, axis );

				}

			}
		`,blending:xi,depthTest:!1,depthWrite:!1})}function oc(){return new fn({name:"EquirectangularToCubeUV",uniforms:{envMap:{value:null}},vertexShader:Ho(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;

			#include <common>

			void main() {

				vec3 outputDirection = normalize( vOutputDirection );
				vec2 uv = equirectUv( outputDirection );

				gl_FragColor = vec4( texture2D ( envMap, uv ).rgb, 1.0 );

			}
		`,blending:xi,depthTest:!1,depthWrite:!1})}function ac(){return new fn({name:"CubemapToCubeUV",uniforms:{envMap:{value:null},flipEnvMap:{value:-1}},vertexShader:Ho(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			uniform float flipEnvMap;

			varying vec3 vOutputDirection;

			uniform samplerCube envMap;

			void main() {

				gl_FragColor = textureCube( envMap, vec3( flipEnvMap * vOutputDirection.x, vOutputDirection.yz ) );

			}
		`,blending:xi,depthTest:!1,depthWrite:!1})}function Ho(){return`

		precision mediump float;
		precision mediump int;

		attribute float faceIndex;

		varying vec3 vOutputDirection;

		// RH coordinate system; PMREM face-indexing convention
		vec3 getDirection( vec2 uv, float face ) {

			uv = 2.0 * uv - 1.0;

			vec3 direction = vec3( uv, 1.0 );

			if ( face == 0.0 ) {

				direction = direction.zyx; // ( 1, v, u ) pos x

			} else if ( face == 1.0 ) {

				direction = direction.xzy;
				direction.xz *= -1.0; // ( -u, 1, -v ) pos y

			} else if ( face == 2.0 ) {

				direction.x *= -1.0; // ( -u, v, 1 ) pos z

			} else if ( face == 3.0 ) {

				direction = direction.zyx;
				direction.xz *= -1.0; // ( -1, v, -u ) neg x

			} else if ( face == 4.0 ) {

				direction = direction.xzy;
				direction.xy *= -1.0; // ( -u, -1, v ) neg y

			} else if ( face == 5.0 ) {

				direction.z *= -1.0; // ( u, v, -1 ) neg z

			}

			return direction;

		}

		void main() {

			vOutputDirection = getDirection( uv, faceIndex );
			gl_Position = vec4( position, 1.0 );

		}
	`}class Uh extends ti{constructor(t=1,e={}){super(t,t,e),this.isWebGLCubeRenderTarget=!0;const n={width:t,height:t,depth:1},s=[n,n,n,n,n,n];this.texture=new _h(s),this._setTextureOptions(e),this.texture.isRenderTargetTexture=!0}fromEquirectangularTexture(t,e){this.texture.type=e.type,this.texture.colorSpace=e.colorSpace,this.texture.generateMipmaps=e.generateMipmaps,this.texture.minFilter=e.minFilter,this.texture.magFilter=e.magFilter;const n={uniforms:{tEquirect:{value:null}},vertexShader:`

				varying vec3 vWorldDirection;

				vec3 transformDirection( in vec3 dir, in mat4 matrix ) {

					return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );

				}

				void main() {

					vWorldDirection = transformDirection( position, modelMatrix );

					#include <begin_vertex>
					#include <project_vertex>

				}
			`,fragmentShader:`

				uniform sampler2D tEquirect;

				varying vec3 vWorldDirection;

				#include <common>

				void main() {

					vec3 direction = normalize( vWorldDirection );

					vec2 sampleUV = equirectUv( direction );

					gl_FragColor = texture2D( tEquirect, sampleUV );

				}
			`},s=new nn(5,5,5),r=new fn({name:"CubemapFromEquirect",uniforms:Xs(n.uniforms),vertexShader:n.vertexShader,fragmentShader:n.fragmentShader,side:vn,blending:xi});r.uniforms.tEquirect.value=e;const o=new xe(s,r),a=e.minFilter;return e.minFilter===Ii&&(e.minFilter=Ke),new p1(1,10,this).update(t,o),e.minFilter=a,o.geometry.dispose(),o.material.dispose(),this}clear(t,e=!0,n=!0,s=!0){const r=t.getRenderTarget();for(let o=0;o<6;o++)t.setRenderTarget(this,o),t.clear(e,n,s);t.setRenderTarget(r)}}function c2(i){let t=new WeakMap,e=new WeakMap,n=null;function s(u,d=!1){return u==null?null:d?o(u):r(u)}function r(u){if(u&&u.isTexture){const d=u.mapping;if(d===jo||d===Zo)if(t.has(u)){const g=t.get(u).texture;return a(g,u.mapping)}else{const g=u.image;if(g&&g.height>0){const x=new Uh(g.height);return x.fromEquirectangularTexture(i,u),t.set(u,x),u.addEventListener("dispose",c),a(x.texture,u.mapping)}else return null}}return u}function o(u){if(u&&u.isTexture){const d=u.mapping,g=d===jo||d===Zo,x=d===Qi||d===Fs;if(g||x){let p=e.get(u);const m=p!==void 0?p.texture.pmremVersion:0;if(u.isRenderTargetTexture&&u.pmremVersion!==m)return n===null&&(n=new sc(i)),p=g?n.fromEquirectangular(u,p):n.fromCubemap(u,p),p.texture.pmremVersion=u.pmremVersion,e.set(u,p),p.texture;if(p!==void 0)return p.texture;{const _=u.image;return g&&_&&_.height>0||x&&_&&l(_)?(n===null&&(n=new sc(i)),p=g?n.fromEquirectangular(u):n.fromCubemap(u),p.texture.pmremVersion=u.pmremVersion,e.set(u,p),u.addEventListener("dispose",h),p.texture):null}}}return u}function a(u,d){return d===jo?u.mapping=Qi:d===Zo&&(u.mapping=Fs),u}function l(u){let d=0;const g=6;for(let x=0;x<g;x++)u[x]!==void 0&&d++;return d===g}function c(u){const d=u.target;d.removeEventListener("dispose",c);const g=t.get(d);g!==void 0&&(t.delete(d),g.dispose())}function h(u){const d=u.target;d.removeEventListener("dispose",h);const g=e.get(d);g!==void 0&&(e.delete(d),g.dispose())}function f(){t=new WeakMap,e=new WeakMap,n!==null&&(n.dispose(),n=null)}return{get:s,dispose:f}}function h2(i){const t={};function e(n){if(t[n]!==void 0)return t[n];const s=i.getExtension(n);return t[n]=s,s}return{has:function(n){return e(n)!==null},init:function(){e("EXT_color_buffer_float"),e("WEBGL_clip_cull_distance"),e("OES_texture_float_linear"),e("EXT_color_buffer_half_float"),e("WEBGL_multisampled_render_to_texture"),e("WEBGL_render_shared_exponent")},get:function(n){const s=e(n);return s===null&&Co("WebGLRenderer: "+n+" extension not supported."),s}}}function u2(i,t,e,n){const s={},r=new WeakMap;function o(f){const u=f.target;u.index!==null&&t.remove(u.index);for(const g in u.attributes)t.remove(u.attributes[g]);u.removeEventListener("dispose",o),delete s[u.id];const d=r.get(u);d&&(t.remove(d),r.delete(u)),n.releaseStatesOfGeometry(u),u.isInstancedBufferGeometry===!0&&delete u._maxInstanceCount,e.memory.geometries--}function a(f,u){return s[u.id]===!0||(u.addEventListener("dispose",o),s[u.id]=!0,e.memory.geometries++),u}function l(f){const u=f.attributes;for(const d in u)t.update(u[d],i.ARRAY_BUFFER)}function c(f){const u=[],d=f.index,g=f.attributes.position;let x=0;if(g===void 0)return;if(d!==null){const _=d.array;x=d.version;for(let M=0,y=_.length;M<y;M+=3){const T=_[M+0],A=_[M+1],C=_[M+2];u.push(T,A,A,C,C,T)}}else{const _=g.array;x=g.version;for(let M=0,y=_.length/3-1;M<y;M+=3){const T=M+0,A=M+1,C=M+2;u.push(T,A,A,C,C,T)}}const p=new(g.count>=65535?mh:ph)(u,1);p.version=x;const m=r.get(f);m&&t.remove(m),r.set(f,p)}function h(f){const u=r.get(f);if(u){const d=f.index;d!==null&&u.version<d.version&&c(f)}else c(f);return r.get(f)}return{get:a,update:l,getWireframeAttribute:h}}function f2(i,t,e){let n;function s(u){n=u}let r,o;function a(u){r=u.type,o=u.bytesPerElement}function l(u,d){i.drawElements(n,d,r,u*o),e.update(d,n,1)}function c(u,d,g){g!==0&&(i.drawElementsInstanced(n,d,r,u*o,g),e.update(d,n,g))}function h(u,d,g){if(g===0)return;t.get("WEBGL_multi_draw").multiDrawElementsWEBGL(n,d,0,r,u,0,g);let p=0;for(let m=0;m<g;m++)p+=d[m];e.update(p,n,1)}function f(u,d,g,x){if(g===0)return;const p=t.get("WEBGL_multi_draw");if(p===null)for(let m=0;m<u.length;m++)c(u[m]/o,d[m],x[m]);else{p.multiDrawElementsInstancedWEBGL(n,d,0,r,u,0,x,0,g);let m=0;for(let _=0;_<g;_++)m+=d[_]*x[_];e.update(m,n,1)}}this.setMode=s,this.setIndex=a,this.render=l,this.renderInstances=c,this.renderMultiDraw=h,this.renderMultiDrawInstances=f}function d2(i){const t={geometries:0,textures:0},e={frame:0,calls:0,triangles:0,points:0,lines:0};function n(r,o,a){switch(e.calls++,o){case i.TRIANGLES:e.triangles+=a*(r/3);break;case i.LINES:e.lines+=a*(r/2);break;case i.LINE_STRIP:e.lines+=a*(r-1);break;case i.LINE_LOOP:e.lines+=a*r;break;case i.POINTS:e.points+=a*r;break;default:Me("WebGLInfo: Unknown draw mode:",o);break}}function s(){e.calls=0,e.triangles=0,e.points=0,e.lines=0}return{memory:t,render:e,programs:null,autoReset:!0,reset:s,update:n}}function p2(i,t,e){const n=new WeakMap,s=new Be;function r(o,a,l){const c=o.morphTargetInfluences,h=a.morphAttributes.position||a.morphAttributes.normal||a.morphAttributes.color,f=h!==void 0?h.length:0;let u=n.get(a);if(u===void 0||u.count!==f){let F=function(){v.dispose(),n.delete(a),a.removeEventListener("dispose",F)};var d=F;u!==void 0&&u.texture.dispose();const g=a.morphAttributes.position!==void 0,x=a.morphAttributes.normal!==void 0,p=a.morphAttributes.color!==void 0,m=a.morphAttributes.position||[],_=a.morphAttributes.normal||[],M=a.morphAttributes.color||[];let y=0;g===!0&&(y=1),x===!0&&(y=2),p===!0&&(y=3);let T=a.attributes.position.count*y,A=1;T>t.maxTextureSize&&(A=Math.ceil(T/t.maxTextureSize),T=t.maxTextureSize);const C=new Float32Array(T*A*4*f),v=new uh(C,T,A,f);v.type=Xn,v.needsUpdate=!0;const b=y*4;for(let P=0;P<f;P++){const D=m[P],k=_[P],V=M[P],N=T*A*4*P;for(let I=0;I<D.count;I++){const U=I*b;g===!0&&(s.fromBufferAttribute(D,I),C[N+U+0]=s.x,C[N+U+1]=s.y,C[N+U+2]=s.z,C[N+U+3]=0),x===!0&&(s.fromBufferAttribute(k,I),C[N+U+4]=s.x,C[N+U+5]=s.y,C[N+U+6]=s.z,C[N+U+7]=0),p===!0&&(s.fromBufferAttribute(V,I),C[N+U+8]=s.x,C[N+U+9]=s.y,C[N+U+10]=s.z,C[N+U+11]=V.itemSize===4?s.w:1)}}u={count:f,texture:v,size:new Tt(T,A)},n.set(a,u),a.addEventListener("dispose",F)}if(o.isInstancedMesh===!0&&o.morphTexture!==null)l.getUniforms().setValue(i,"morphTexture",o.morphTexture,e);else{let g=0;for(let p=0;p<c.length;p++)g+=c[p];const x=a.morphTargetsRelative?1:1-g;l.getUniforms().setValue(i,"morphTargetBaseInfluence",x),l.getUniforms().setValue(i,"morphTargetInfluences",c)}l.getUniforms().setValue(i,"morphTargetsTexture",u.texture,e),l.getUniforms().setValue(i,"morphTargetsTextureSize",u.size)}return{update:r}}function m2(i,t,e,n,s){let r=new WeakMap;function o(c){const h=s.render.frame,f=c.geometry,u=t.get(c,f);if(r.get(u)!==h&&(t.update(u),r.set(u,h)),c.isInstancedMesh&&(c.hasEventListener("dispose",l)===!1&&c.addEventListener("dispose",l),r.get(c)!==h&&(e.update(c.instanceMatrix,i.ARRAY_BUFFER),c.instanceColor!==null&&e.update(c.instanceColor,i.ARRAY_BUFFER),r.set(c,h))),c.isSkinnedMesh){const d=c.skeleton;r.get(d)!==h&&(d.update(),r.set(d,h))}return u}function a(){r=new WeakMap}function l(c){const h=c.target;h.removeEventListener("dispose",l),n.releaseStatesOfObject(h),e.remove(h.instanceMatrix),h.instanceColor!==null&&e.remove(h.instanceColor)}return{update:o,dispose:a}}const g2={[Kc]:"LINEAR_TONE_MAPPING",[Jc]:"REINHARD_TONE_MAPPING",[$c]:"CINEON_TONE_MAPPING",[k0]:"ACES_FILMIC_TONE_MAPPING",[th]:"AGX_TONE_MAPPING",[eh]:"NEUTRAL_TONE_MAPPING",[Qc]:"CUSTOM_TONE_MAPPING"};function x2(i,t,e,n,s){const r=new ti(t,e,{type:i,depthBuffer:n,stencilBuffer:s}),o=new ti(t,e,{type:vi,depthBuffer:!1,stencilBuffer:!1}),a=new _e;a.setAttribute("position",new $t([-1,3,0,-1,-1,0,3,-1,0],3)),a.setAttribute("uv",new $t([0,2,0,0,2,0],2));const l=new o1({uniforms:{tDiffuse:{value:null}},vertexShader:`
			precision highp float;

			uniform mat4 modelViewMatrix;
			uniform mat4 projectionMatrix;

			attribute vec3 position;
			attribute vec2 uv;

			varying vec2 vUv;

			void main() {
				vUv = uv;
				gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
			}`,fragmentShader:`
			precision highp float;

			uniform sampler2D tDiffuse;

			varying vec2 vUv;

			#include <tonemapping_pars_fragment>
			#include <colorspace_pars_fragment>

			void main() {
				gl_FragColor = texture2D( tDiffuse, vUv );

				#ifdef LINEAR_TONE_MAPPING
					gl_FragColor.rgb = LinearToneMapping( gl_FragColor.rgb );
				#elif defined( REINHARD_TONE_MAPPING )
					gl_FragColor.rgb = ReinhardToneMapping( gl_FragColor.rgb );
				#elif defined( CINEON_TONE_MAPPING )
					gl_FragColor.rgb = CineonToneMapping( gl_FragColor.rgb );
				#elif defined( ACES_FILMIC_TONE_MAPPING )
					gl_FragColor.rgb = ACESFilmicToneMapping( gl_FragColor.rgb );
				#elif defined( AGX_TONE_MAPPING )
					gl_FragColor.rgb = AgXToneMapping( gl_FragColor.rgb );
				#elif defined( NEUTRAL_TONE_MAPPING )
					gl_FragColor.rgb = NeutralToneMapping( gl_FragColor.rgb );
				#elif defined( CUSTOM_TONE_MAPPING )
					gl_FragColor.rgb = CustomToneMapping( gl_FragColor.rgb );
				#endif

				#ifdef SRGB_TRANSFER
					gl_FragColor = sRGBTransferOETF( gl_FragColor );
				#endif
			}`,depthTest:!1,depthWrite:!1}),c=new xe(a,l),h=new sl(-1,1,1,-1,0,1);let f=null,u=null,d=!1,g,x=null,p=[],m=!1;this.setSize=function(_,M){r.setSize(_,M),o.setSize(_,M);for(let y=0;y<p.length;y++){const T=p[y];T.setSize&&T.setSize(_,M)}},this.setEffects=function(_){p=_,m=p.length>0&&p[0].isRenderPass===!0;const M=r.width,y=r.height;for(let T=0;T<p.length;T++){const A=p[T];A.setSize&&A.setSize(M,y)}},this.begin=function(_,M){if(d||_.toneMapping===Qn&&p.length===0)return!1;if(x=M,M!==null){const y=M.width,T=M.height;(r.width!==y||r.height!==T)&&this.setSize(y,T)}return m===!1&&_.setRenderTarget(r),g=_.toneMapping,_.toneMapping=Qn,!0},this.hasRenderPass=function(){return m},this.end=function(_,M){_.toneMapping=g,d=!0;let y=r,T=o;for(let A=0;A<p.length;A++){const C=p[A];if(C.enabled!==!1&&(C.render(_,T,y,M),C.needsSwap!==!1)){const v=y;y=T,T=v}}if(f!==_.outputColorSpace||u!==_.toneMapping){f=_.outputColorSpace,u=_.toneMapping,l.defines={},ye.getTransfer(f)===we&&(l.defines.SRGB_TRANSFER="");const A=g2[u];A&&(l.defines[A]=""),l.needsUpdate=!0}l.uniforms.tDiffuse.value=y.texture,_.setRenderTarget(x),_.render(c,h),x=null,d=!1},this.isCompositing=function(){return d},this.dispose=function(){r.dispose(),o.dispose(),a.dispose(),l.dispose()}}const Nh=new un,D0=new Tr(1,1),Fh=new uh,Oh=new rf,zh=new _h,lc=[],cc=[],hc=new Float32Array(16),uc=new Float32Array(9),fc=new Float32Array(4);function Ys(i,t,e){const n=i[0];if(n<=0||n>0)return i;const s=t*e;let r=lc[s];if(r===void 0&&(r=new Float32Array(s),lc[s]=r),t!==0){n.toArray(r,0);for(let o=1,a=0;o!==t;++o)a+=e,i[o].toArray(r,a)}return r}function Je(i,t){if(i.length!==t.length)return!1;for(let e=0,n=i.length;e<n;e++)if(i[e]!==t[e])return!1;return!0}function $e(i,t){for(let e=0,n=t.length;e<n;e++)i[e]=t[e]}function Wo(i,t){let e=cc[t];e===void 0&&(e=new Int32Array(t),cc[t]=e);for(let n=0;n!==t;++n)e[n]=i.allocateTextureUnit();return e}function _2(i,t){const e=this.cache;e[0]!==t&&(i.uniform1f(this.addr,t),e[0]=t)}function v2(i,t){const e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y)&&(i.uniform2f(this.addr,t.x,t.y),e[0]=t.x,e[1]=t.y);else{if(Je(e,t))return;i.uniform2fv(this.addr,t),$e(e,t)}}function M2(i,t){const e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z)&&(i.uniform3f(this.addr,t.x,t.y,t.z),e[0]=t.x,e[1]=t.y,e[2]=t.z);else if(t.r!==void 0)(e[0]!==t.r||e[1]!==t.g||e[2]!==t.b)&&(i.uniform3f(this.addr,t.r,t.g,t.b),e[0]=t.r,e[1]=t.g,e[2]=t.b);else{if(Je(e,t))return;i.uniform3fv(this.addr,t),$e(e,t)}}function y2(i,t){const e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z||e[3]!==t.w)&&(i.uniform4f(this.addr,t.x,t.y,t.z,t.w),e[0]=t.x,e[1]=t.y,e[2]=t.z,e[3]=t.w);else{if(Je(e,t))return;i.uniform4fv(this.addr,t),$e(e,t)}}function S2(i,t){const e=this.cache,n=t.elements;if(n===void 0){if(Je(e,t))return;i.uniformMatrix2fv(this.addr,!1,t),$e(e,t)}else{if(Je(e,n))return;fc.set(n),i.uniformMatrix2fv(this.addr,!1,fc),$e(e,n)}}function b2(i,t){const e=this.cache,n=t.elements;if(n===void 0){if(Je(e,t))return;i.uniformMatrix3fv(this.addr,!1,t),$e(e,t)}else{if(Je(e,n))return;uc.set(n),i.uniformMatrix3fv(this.addr,!1,uc),$e(e,n)}}function w2(i,t){const e=this.cache,n=t.elements;if(n===void 0){if(Je(e,t))return;i.uniformMatrix4fv(this.addr,!1,t),$e(e,t)}else{if(Je(e,n))return;hc.set(n),i.uniformMatrix4fv(this.addr,!1,hc),$e(e,n)}}function E2(i,t){const e=this.cache;e[0]!==t&&(i.uniform1i(this.addr,t),e[0]=t)}function T2(i,t){const e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y)&&(i.uniform2i(this.addr,t.x,t.y),e[0]=t.x,e[1]=t.y);else{if(Je(e,t))return;i.uniform2iv(this.addr,t),$e(e,t)}}function A2(i,t){const e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z)&&(i.uniform3i(this.addr,t.x,t.y,t.z),e[0]=t.x,e[1]=t.y,e[2]=t.z);else{if(Je(e,t))return;i.uniform3iv(this.addr,t),$e(e,t)}}function C2(i,t){const e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z||e[3]!==t.w)&&(i.uniform4i(this.addr,t.x,t.y,t.z,t.w),e[0]=t.x,e[1]=t.y,e[2]=t.z,e[3]=t.w);else{if(Je(e,t))return;i.uniform4iv(this.addr,t),$e(e,t)}}function R2(i,t){const e=this.cache;e[0]!==t&&(i.uniform1ui(this.addr,t),e[0]=t)}function P2(i,t){const e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y)&&(i.uniform2ui(this.addr,t.x,t.y),e[0]=t.x,e[1]=t.y);else{if(Je(e,t))return;i.uniform2uiv(this.addr,t),$e(e,t)}}function D2(i,t){const e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z)&&(i.uniform3ui(this.addr,t.x,t.y,t.z),e[0]=t.x,e[1]=t.y,e[2]=t.z);else{if(Je(e,t))return;i.uniform3uiv(this.addr,t),$e(e,t)}}function L2(i,t){const e=this.cache;if(t.x!==void 0)(e[0]!==t.x||e[1]!==t.y||e[2]!==t.z||e[3]!==t.w)&&(i.uniform4ui(this.addr,t.x,t.y,t.z,t.w),e[0]=t.x,e[1]=t.y,e[2]=t.z,e[3]=t.w);else{if(Je(e,t))return;i.uniform4uiv(this.addr,t),$e(e,t)}}function I2(i,t,e){const n=this.cache,s=e.allocateTextureUnit();n[0]!==s&&(i.uniform1i(this.addr,s),n[0]=s);let r;this.type===i.SAMPLER_2D_SHADOW?(D0.compareFunction=e.isReversedDepthBuffer()?j0:Y0,r=D0):r=Nh,e.setTexture2D(t||r,s)}function U2(i,t,e){const n=this.cache,s=e.allocateTextureUnit();n[0]!==s&&(i.uniform1i(this.addr,s),n[0]=s),e.setTexture3D(t||Oh,s)}function N2(i,t,e){const n=this.cache,s=e.allocateTextureUnit();n[0]!==s&&(i.uniform1i(this.addr,s),n[0]=s),e.setTextureCube(t||zh,s)}function F2(i,t,e){const n=this.cache,s=e.allocateTextureUnit();n[0]!==s&&(i.uniform1i(this.addr,s),n[0]=s),e.setTexture2DArray(t||Fh,s)}function O2(i){switch(i){case 5126:return _2;case 35664:return v2;case 35665:return M2;case 35666:return y2;case 35674:return S2;case 35675:return b2;case 35676:return w2;case 5124:case 35670:return E2;case 35667:case 35671:return T2;case 35668:case 35672:return A2;case 35669:case 35673:return C2;case 5125:return R2;case 36294:return P2;case 36295:return D2;case 36296:return L2;case 35678:case 36198:case 36298:case 36306:case 35682:return I2;case 35679:case 36299:case 36307:return U2;case 35680:case 36300:case 36308:case 36293:return N2;case 36289:case 36303:case 36311:case 36292:return F2}}function z2(i,t){i.uniform1fv(this.addr,t)}function B2(i,t){const e=Ys(t,this.size,2);i.uniform2fv(this.addr,e)}function k2(i,t){const e=Ys(t,this.size,3);i.uniform3fv(this.addr,e)}function V2(i,t){const e=Ys(t,this.size,4);i.uniform4fv(this.addr,e)}function G2(i,t){const e=Ys(t,this.size,4);i.uniformMatrix2fv(this.addr,!1,e)}function H2(i,t){const e=Ys(t,this.size,9);i.uniformMatrix3fv(this.addr,!1,e)}function W2(i,t){const e=Ys(t,this.size,16);i.uniformMatrix4fv(this.addr,!1,e)}function X2(i,t){i.uniform1iv(this.addr,t)}function q2(i,t){i.uniform2iv(this.addr,t)}function Y2(i,t){i.uniform3iv(this.addr,t)}function j2(i,t){i.uniform4iv(this.addr,t)}function Z2(i,t){i.uniform1uiv(this.addr,t)}function K2(i,t){i.uniform2uiv(this.addr,t)}function J2(i,t){i.uniform3uiv(this.addr,t)}function $2(i,t){i.uniform4uiv(this.addr,t)}function Q2(i,t,e){const n=this.cache,s=t.length,r=Wo(e,s);Je(n,r)||(i.uniform1iv(this.addr,r),$e(n,r));let o;this.type===i.SAMPLER_2D_SHADOW?o=D0:o=Nh;for(let a=0;a!==s;++a)e.setTexture2D(t[a]||o,r[a])}function tm(i,t,e){const n=this.cache,s=t.length,r=Wo(e,s);Je(n,r)||(i.uniform1iv(this.addr,r),$e(n,r));for(let o=0;o!==s;++o)e.setTexture3D(t[o]||Oh,r[o])}function em(i,t,e){const n=this.cache,s=t.length,r=Wo(e,s);Je(n,r)||(i.uniform1iv(this.addr,r),$e(n,r));for(let o=0;o!==s;++o)e.setTextureCube(t[o]||zh,r[o])}function nm(i,t,e){const n=this.cache,s=t.length,r=Wo(e,s);Je(n,r)||(i.uniform1iv(this.addr,r),$e(n,r));for(let o=0;o!==s;++o)e.setTexture2DArray(t[o]||Fh,r[o])}function im(i){switch(i){case 5126:return z2;case 35664:return B2;case 35665:return k2;case 35666:return V2;case 35674:return G2;case 35675:return H2;case 35676:return W2;case 5124:case 35670:return X2;case 35667:case 35671:return q2;case 35668:case 35672:return Y2;case 35669:case 35673:return j2;case 5125:return Z2;case 36294:return K2;case 36295:return J2;case 36296:return $2;case 35678:case 36198:case 36298:case 36306:case 35682:return Q2;case 35679:case 36299:case 36307:return tm;case 35680:case 36300:case 36308:case 36293:return em;case 36289:case 36303:case 36311:case 36292:return nm}}class sm{constructor(t,e,n){this.id=t,this.addr=n,this.cache=[],this.type=e.type,this.setValue=O2(e.type)}}class rm{constructor(t,e,n){this.id=t,this.addr=n,this.cache=[],this.type=e.type,this.size=e.size,this.setValue=im(e.type)}}class om{constructor(t){this.id=t,this.seq=[],this.map={}}setValue(t,e,n){const s=this.seq;for(let r=0,o=s.length;r!==o;++r){const a=s[r];a.setValue(t,e[a.id],n)}}}const Ca=/(\w+)(\])?(\[|\.)?/g;function dc(i,t){i.seq.push(t),i.map[t.id]=t}function am(i,t,e){const n=i.name,s=n.length;for(Ca.lastIndex=0;;){const r=Ca.exec(n),o=Ca.lastIndex;let a=r[1];const l=r[2]==="]",c=r[3];if(l&&(a=a|0),c===void 0||c==="["&&o+2===s){dc(e,c===void 0?new sm(a,i,t):new rm(a,i,t));break}else{let f=e.map[a];f===void 0&&(f=new om(a),dc(e,f)),e=f}}}class yo{constructor(t,e){this.seq=[],this.map={};const n=t.getProgramParameter(e,t.ACTIVE_UNIFORMS);for(let o=0;o<n;++o){const a=t.getActiveUniform(e,o),l=t.getUniformLocation(e,a.name);am(a,l,this)}const s=[],r=[];for(const o of this.seq)o.type===t.SAMPLER_2D_SHADOW||o.type===t.SAMPLER_CUBE_SHADOW||o.type===t.SAMPLER_2D_ARRAY_SHADOW?s.push(o):r.push(o);s.length>0&&(this.seq=s.concat(r))}setValue(t,e,n,s){const r=this.map[e];r!==void 0&&r.setValue(t,n,s)}setOptional(t,e,n){const s=e[n];s!==void 0&&this.setValue(t,n,s)}static upload(t,e,n,s){for(let r=0,o=e.length;r!==o;++r){const a=e[r],l=n[a.id];l.needsUpdate!==!1&&a.setValue(t,l.value,s)}}static seqWithValue(t,e){const n=[];for(let s=0,r=t.length;s!==r;++s){const o=t[s];o.id in e&&n.push(o)}return n}}function pc(i,t,e){const n=i.createShader(t);return i.shaderSource(n,e),i.compileShader(n),n}const lm=37297;let cm=0;function hm(i,t){const e=i.split(`
`),n=[],s=Math.max(t-6,0),r=Math.min(t+6,e.length);for(let o=s;o<r;o++){const a=o+1;n.push(`${a===t?">":" "} ${a}: ${e[o]}`)}return n.join(`
`)}const mc=new de;function um(i){ye._getMatrix(mc,ye.workingColorSpace,i);const t=`mat3( ${mc.elements.map(e=>e.toFixed(4))} )`;switch(ye.getTransfer(i)){case To:return[t,"LinearTransferOETF"];case we:return[t,"sRGBTransferOETF"];default:return le("WebGLProgram: Unsupported color space: ",i),[t,"LinearTransferOETF"]}}function gc(i,t,e){const n=i.getShaderParameter(t,i.COMPILE_STATUS),r=(i.getShaderInfoLog(t)||"").trim();if(n&&r==="")return"";const o=/ERROR: 0:(\d+)/.exec(r);if(o){const a=parseInt(o[1]);return e.toUpperCase()+`

`+r+`

`+hm(i.getShaderSource(t),a)}else return r}function fm(i,t){const e=um(t);return[`vec4 ${i}( vec4 value ) {`,`	return ${e[1]}( vec4( value.rgb * ${e[0]}, value.a ) );`,"}"].join(`
`)}const dm={[Kc]:"Linear",[Jc]:"Reinhard",[$c]:"Cineon",[k0]:"ACESFilmic",[th]:"AgX",[eh]:"Neutral",[Qc]:"Custom"};function pm(i,t){const e=dm[t];return e===void 0?(le("WebGLProgram: Unsupported toneMapping:",t),"vec3 "+i+"( vec3 color ) { return LinearToneMapping( color ); }"):"vec3 "+i+"( vec3 color ) { return "+e+"ToneMapping( color ); }"}const co=new O;function mm(){ye.getLuminanceCoefficients(co);const i=co.x.toFixed(4),t=co.y.toFixed(4),e=co.z.toFixed(4);return["float luminance( const in vec3 rgb ) {",`	const vec3 weights = vec3( ${i}, ${t}, ${e} );`,"	return dot( weights, rgb );","}"].join(`
`)}function gm(i){return[i.extensionClipCullDistance?"#extension GL_ANGLE_clip_cull_distance : require":"",i.extensionMultiDraw?"#extension GL_ANGLE_multi_draw : require":""].filter(hr).join(`
`)}function xm(i){const t=[];for(const e in i){const n=i[e];n!==!1&&t.push("#define "+e+" "+n)}return t.join(`
`)}function _m(i,t){const e={},n=i.getProgramParameter(t,i.ACTIVE_ATTRIBUTES);for(let s=0;s<n;s++){const r=i.getActiveAttrib(t,s),o=r.name;let a=1;r.type===i.FLOAT_MAT2&&(a=2),r.type===i.FLOAT_MAT3&&(a=3),r.type===i.FLOAT_MAT4&&(a=4),e[o]={type:r.type,location:i.getAttribLocation(t,o),locationSize:a}}return e}function hr(i){return i!==""}function xc(i,t){const e=t.numSpotLightShadows+t.numSpotLightMaps-t.numSpotLightShadowsWithMaps;return i.replace(/NUM_DIR_LIGHTS/g,t.numDirLights).replace(/NUM_SPOT_LIGHTS/g,t.numSpotLights).replace(/NUM_SPOT_LIGHT_MAPS/g,t.numSpotLightMaps).replace(/NUM_SPOT_LIGHT_COORDS/g,e).replace(/NUM_RECT_AREA_LIGHTS/g,t.numRectAreaLights).replace(/NUM_POINT_LIGHTS/g,t.numPointLights).replace(/NUM_HEMI_LIGHTS/g,t.numHemiLights).replace(/NUM_DIR_LIGHT_SHADOWS/g,t.numDirLightShadows).replace(/NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS/g,t.numSpotLightShadowsWithMaps).replace(/NUM_SPOT_LIGHT_SHADOWS/g,t.numSpotLightShadows).replace(/NUM_POINT_LIGHT_SHADOWS/g,t.numPointLightShadows)}function _c(i,t){return i.replace(/NUM_CLIPPING_PLANES/g,t.numClippingPlanes).replace(/UNION_CLIPPING_PLANES/g,t.numClippingPlanes-t.numClipIntersection)}const vm=/^[ \t]*#include +<([\w\d./]+)>/gm;function L0(i){return i.replace(vm,ym)}const Mm=new Map;function ym(i,t){let e=pe[t];if(e===void 0){const n=Mm.get(t);if(n!==void 0)e=pe[n],le('WebGLRenderer: Shader chunk "%s" has been deprecated. Use "%s" instead.',t,n);else throw new Error("Can not resolve #include <"+t+">")}return L0(e)}const Sm=/#pragma unroll_loop_start\s+for\s*\(\s*int\s+i\s*=\s*(\d+)\s*;\s*i\s*<\s*(\d+)\s*;\s*i\s*\+\+\s*\)\s*{([\s\S]+?)}\s+#pragma unroll_loop_end/g;function vc(i){return i.replace(Sm,bm)}function bm(i,t,e,n){let s="";for(let r=parseInt(t);r<parseInt(e);r++)s+=n.replace(/\[\s*i\s*\]/g,"[ "+r+" ]").replace(/UNROLLED_LOOP_INDEX/g,r);return s}function Mc(i){let t=`precision ${i.precision} float;
	precision ${i.precision} int;
	precision ${i.precision} sampler2D;
	precision ${i.precision} samplerCube;
	precision ${i.precision} sampler3D;
	precision ${i.precision} sampler2DArray;
	precision ${i.precision} sampler2DShadow;
	precision ${i.precision} samplerCubeShadow;
	precision ${i.precision} sampler2DArrayShadow;
	precision ${i.precision} isampler2D;
	precision ${i.precision} isampler3D;
	precision ${i.precision} isamplerCube;
	precision ${i.precision} isampler2DArray;
	precision ${i.precision} usampler2D;
	precision ${i.precision} usampler3D;
	precision ${i.precision} usamplerCube;
	precision ${i.precision} usampler2DArray;
	`;return i.precision==="highp"?t+=`
#define HIGH_PRECISION`:i.precision==="mediump"?t+=`
#define MEDIUM_PRECISION`:i.precision==="lowp"&&(t+=`
#define LOW_PRECISION`),t}const wm={[pr]:"SHADOWMAP_TYPE_PCF",[lr]:"SHADOWMAP_TYPE_VSM"};function Em(i){return wm[i.shadowMapType]||"SHADOWMAP_TYPE_BASIC"}const Tm={[Qi]:"ENVMAP_TYPE_CUBE",[Fs]:"ENVMAP_TYPE_CUBE",[Bo]:"ENVMAP_TYPE_CUBE_UV"};function Am(i){return i.envMap===!1?"ENVMAP_TYPE_CUBE":Tm[i.envMapMode]||"ENVMAP_TYPE_CUBE"}const Cm={[Fs]:"ENVMAP_MODE_REFRACTION"};function Rm(i){return i.envMap===!1?"ENVMAP_MODE_REFLECTION":Cm[i.envMapMode]||"ENVMAP_MODE_REFLECTION"}const Pm={[Zc]:"ENVMAP_BLENDING_MULTIPLY",[yu]:"ENVMAP_BLENDING_MIX",[Su]:"ENVMAP_BLENDING_ADD"};function Dm(i){return i.envMap===!1?"ENVMAP_BLENDING_NONE":Pm[i.combine]||"ENVMAP_BLENDING_NONE"}function Lm(i){const t=i.envMapCubeUVHeight;if(t===null)return null;const e=Math.log2(t)-2,n=1/t;return{texelWidth:1/(3*Math.max(Math.pow(2,e),112)),texelHeight:n,maxMip:e}}function Im(i,t,e,n){const s=i.getContext(),r=e.defines;let o=e.vertexShader,a=e.fragmentShader;const l=Em(e),c=Am(e),h=Rm(e),f=Dm(e),u=Lm(e),d=gm(e),g=xm(r),x=s.createProgram();let p,m,_=e.glslVersion?"#version "+e.glslVersion+`
`:"";e.isRawShaderMaterial?(p=["#define SHADER_TYPE "+e.shaderType,"#define SHADER_NAME "+e.shaderName,g].filter(hr).join(`
`),p.length>0&&(p+=`
`),m=["#define SHADER_TYPE "+e.shaderType,"#define SHADER_NAME "+e.shaderName,g].filter(hr).join(`
`),m.length>0&&(m+=`
`)):(p=[Mc(e),"#define SHADER_TYPE "+e.shaderType,"#define SHADER_NAME "+e.shaderName,g,e.extensionClipCullDistance?"#define USE_CLIP_DISTANCE":"",e.batching?"#define USE_BATCHING":"",e.batchingColor?"#define USE_BATCHING_COLOR":"",e.instancing?"#define USE_INSTANCING":"",e.instancingColor?"#define USE_INSTANCING_COLOR":"",e.instancingMorph?"#define USE_INSTANCING_MORPH":"",e.useFog&&e.fog?"#define USE_FOG":"",e.useFog&&e.fogExp2?"#define FOG_EXP2":"",e.map?"#define USE_MAP":"",e.envMap?"#define USE_ENVMAP":"",e.envMap?"#define "+h:"",e.lightMap?"#define USE_LIGHTMAP":"",e.aoMap?"#define USE_AOMAP":"",e.bumpMap?"#define USE_BUMPMAP":"",e.normalMap?"#define USE_NORMALMAP":"",e.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",e.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",e.displacementMap?"#define USE_DISPLACEMENTMAP":"",e.emissiveMap?"#define USE_EMISSIVEMAP":"",e.anisotropy?"#define USE_ANISOTROPY":"",e.anisotropyMap?"#define USE_ANISOTROPYMAP":"",e.clearcoatMap?"#define USE_CLEARCOATMAP":"",e.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",e.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",e.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",e.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",e.specularMap?"#define USE_SPECULARMAP":"",e.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",e.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",e.roughnessMap?"#define USE_ROUGHNESSMAP":"",e.metalnessMap?"#define USE_METALNESSMAP":"",e.alphaMap?"#define USE_ALPHAMAP":"",e.alphaHash?"#define USE_ALPHAHASH":"",e.transmission?"#define USE_TRANSMISSION":"",e.transmissionMap?"#define USE_TRANSMISSIONMAP":"",e.thicknessMap?"#define USE_THICKNESSMAP":"",e.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",e.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",e.mapUv?"#define MAP_UV "+e.mapUv:"",e.alphaMapUv?"#define ALPHAMAP_UV "+e.alphaMapUv:"",e.lightMapUv?"#define LIGHTMAP_UV "+e.lightMapUv:"",e.aoMapUv?"#define AOMAP_UV "+e.aoMapUv:"",e.emissiveMapUv?"#define EMISSIVEMAP_UV "+e.emissiveMapUv:"",e.bumpMapUv?"#define BUMPMAP_UV "+e.bumpMapUv:"",e.normalMapUv?"#define NORMALMAP_UV "+e.normalMapUv:"",e.displacementMapUv?"#define DISPLACEMENTMAP_UV "+e.displacementMapUv:"",e.metalnessMapUv?"#define METALNESSMAP_UV "+e.metalnessMapUv:"",e.roughnessMapUv?"#define ROUGHNESSMAP_UV "+e.roughnessMapUv:"",e.anisotropyMapUv?"#define ANISOTROPYMAP_UV "+e.anisotropyMapUv:"",e.clearcoatMapUv?"#define CLEARCOATMAP_UV "+e.clearcoatMapUv:"",e.clearcoatNormalMapUv?"#define CLEARCOAT_NORMALMAP_UV "+e.clearcoatNormalMapUv:"",e.clearcoatRoughnessMapUv?"#define CLEARCOAT_ROUGHNESSMAP_UV "+e.clearcoatRoughnessMapUv:"",e.iridescenceMapUv?"#define IRIDESCENCEMAP_UV "+e.iridescenceMapUv:"",e.iridescenceThicknessMapUv?"#define IRIDESCENCE_THICKNESSMAP_UV "+e.iridescenceThicknessMapUv:"",e.sheenColorMapUv?"#define SHEEN_COLORMAP_UV "+e.sheenColorMapUv:"",e.sheenRoughnessMapUv?"#define SHEEN_ROUGHNESSMAP_UV "+e.sheenRoughnessMapUv:"",e.specularMapUv?"#define SPECULARMAP_UV "+e.specularMapUv:"",e.specularColorMapUv?"#define SPECULAR_COLORMAP_UV "+e.specularColorMapUv:"",e.specularIntensityMapUv?"#define SPECULAR_INTENSITYMAP_UV "+e.specularIntensityMapUv:"",e.transmissionMapUv?"#define TRANSMISSIONMAP_UV "+e.transmissionMapUv:"",e.thicknessMapUv?"#define THICKNESSMAP_UV "+e.thicknessMapUv:"",e.vertexTangents&&e.flatShading===!1?"#define USE_TANGENT":"",e.vertexColors?"#define USE_COLOR":"",e.vertexAlphas?"#define USE_COLOR_ALPHA":"",e.vertexUv1s?"#define USE_UV1":"",e.vertexUv2s?"#define USE_UV2":"",e.vertexUv3s?"#define USE_UV3":"",e.pointsUvs?"#define USE_POINTS_UV":"",e.flatShading?"#define FLAT_SHADED":"",e.skinning?"#define USE_SKINNING":"",e.morphTargets?"#define USE_MORPHTARGETS":"",e.morphNormals&&e.flatShading===!1?"#define USE_MORPHNORMALS":"",e.morphColors?"#define USE_MORPHCOLORS":"",e.morphTargetsCount>0?"#define MORPHTARGETS_TEXTURE_STRIDE "+e.morphTextureStride:"",e.morphTargetsCount>0?"#define MORPHTARGETS_COUNT "+e.morphTargetsCount:"",e.doubleSided?"#define DOUBLE_SIDED":"",e.flipSided?"#define FLIP_SIDED":"",e.shadowMapEnabled?"#define USE_SHADOWMAP":"",e.shadowMapEnabled?"#define "+l:"",e.sizeAttenuation?"#define USE_SIZEATTENUATION":"",e.numLightProbes>0?"#define USE_LIGHT_PROBES":"",e.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",e.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 modelMatrix;","uniform mat4 modelViewMatrix;","uniform mat4 projectionMatrix;","uniform mat4 viewMatrix;","uniform mat3 normalMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;","#ifdef USE_INSTANCING","	attribute mat4 instanceMatrix;","#endif","#ifdef USE_INSTANCING_COLOR","	attribute vec3 instanceColor;","#endif","#ifdef USE_INSTANCING_MORPH","	uniform sampler2D morphTexture;","#endif","attribute vec3 position;","attribute vec3 normal;","attribute vec2 uv;","#ifdef USE_UV1","	attribute vec2 uv1;","#endif","#ifdef USE_UV2","	attribute vec2 uv2;","#endif","#ifdef USE_UV3","	attribute vec2 uv3;","#endif","#ifdef USE_TANGENT","	attribute vec4 tangent;","#endif","#if defined( USE_COLOR_ALPHA )","	attribute vec4 color;","#elif defined( USE_COLOR )","	attribute vec3 color;","#endif","#ifdef USE_SKINNING","	attribute vec4 skinIndex;","	attribute vec4 skinWeight;","#endif",`
`].filter(hr).join(`
`),m=[Mc(e),"#define SHADER_TYPE "+e.shaderType,"#define SHADER_NAME "+e.shaderName,g,e.useFog&&e.fog?"#define USE_FOG":"",e.useFog&&e.fogExp2?"#define FOG_EXP2":"",e.alphaToCoverage?"#define ALPHA_TO_COVERAGE":"",e.map?"#define USE_MAP":"",e.matcap?"#define USE_MATCAP":"",e.envMap?"#define USE_ENVMAP":"",e.envMap?"#define "+c:"",e.envMap?"#define "+h:"",e.envMap?"#define "+f:"",u?"#define CUBEUV_TEXEL_WIDTH "+u.texelWidth:"",u?"#define CUBEUV_TEXEL_HEIGHT "+u.texelHeight:"",u?"#define CUBEUV_MAX_MIP "+u.maxMip+".0":"",e.lightMap?"#define USE_LIGHTMAP":"",e.aoMap?"#define USE_AOMAP":"",e.bumpMap?"#define USE_BUMPMAP":"",e.normalMap?"#define USE_NORMALMAP":"",e.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",e.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",e.emissiveMap?"#define USE_EMISSIVEMAP":"",e.anisotropy?"#define USE_ANISOTROPY":"",e.anisotropyMap?"#define USE_ANISOTROPYMAP":"",e.clearcoat?"#define USE_CLEARCOAT":"",e.clearcoatMap?"#define USE_CLEARCOATMAP":"",e.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",e.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",e.dispersion?"#define USE_DISPERSION":"",e.iridescence?"#define USE_IRIDESCENCE":"",e.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",e.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",e.specularMap?"#define USE_SPECULARMAP":"",e.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",e.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",e.roughnessMap?"#define USE_ROUGHNESSMAP":"",e.metalnessMap?"#define USE_METALNESSMAP":"",e.alphaMap?"#define USE_ALPHAMAP":"",e.alphaTest?"#define USE_ALPHATEST":"",e.alphaHash?"#define USE_ALPHAHASH":"",e.sheen?"#define USE_SHEEN":"",e.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",e.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",e.transmission?"#define USE_TRANSMISSION":"",e.transmissionMap?"#define USE_TRANSMISSIONMAP":"",e.thicknessMap?"#define USE_THICKNESSMAP":"",e.vertexTangents&&e.flatShading===!1?"#define USE_TANGENT":"",e.vertexColors||e.instancingColor?"#define USE_COLOR":"",e.vertexAlphas||e.batchingColor?"#define USE_COLOR_ALPHA":"",e.vertexUv1s?"#define USE_UV1":"",e.vertexUv2s?"#define USE_UV2":"",e.vertexUv3s?"#define USE_UV3":"",e.pointsUvs?"#define USE_POINTS_UV":"",e.gradientMap?"#define USE_GRADIENTMAP":"",e.flatShading?"#define FLAT_SHADED":"",e.doubleSided?"#define DOUBLE_SIDED":"",e.flipSided?"#define FLIP_SIDED":"",e.shadowMapEnabled?"#define USE_SHADOWMAP":"",e.shadowMapEnabled?"#define "+l:"",e.premultipliedAlpha?"#define PREMULTIPLIED_ALPHA":"",e.numLightProbes>0?"#define USE_LIGHT_PROBES":"",e.decodeVideoTexture?"#define DECODE_VIDEO_TEXTURE":"",e.decodeVideoTextureEmissive?"#define DECODE_VIDEO_TEXTURE_EMISSIVE":"",e.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",e.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 viewMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;",e.toneMapping!==Qn?"#define TONE_MAPPING":"",e.toneMapping!==Qn?pe.tonemapping_pars_fragment:"",e.toneMapping!==Qn?pm("toneMapping",e.toneMapping):"",e.dithering?"#define DITHERING":"",e.opaque?"#define OPAQUE":"",pe.colorspace_pars_fragment,fm("linearToOutputTexel",e.outputColorSpace),mm(),e.useDepthPacking?"#define DEPTH_PACKING "+e.depthPacking:"",`
`].filter(hr).join(`
`)),o=L0(o),o=xc(o,e),o=_c(o,e),a=L0(a),a=xc(a,e),a=_c(a,e),o=vc(o),a=vc(a),e.isRawShaderMaterial!==!0&&(_=`#version 300 es
`,p=[d,"#define attribute in","#define varying out","#define texture2D texture"].join(`
`)+`
`+p,m=["#define varying in",e.glslVersion===_l?"":"layout(location = 0) out highp vec4 pc_fragColor;",e.glslVersion===_l?"":"#define gl_FragColor pc_fragColor","#define gl_FragDepthEXT gl_FragDepth","#define texture2D texture","#define textureCube texture","#define texture2DProj textureProj","#define texture2DLodEXT textureLod","#define texture2DProjLodEXT textureProjLod","#define textureCubeLodEXT textureLod","#define texture2DGradEXT textureGrad","#define texture2DProjGradEXT textureProjGrad","#define textureCubeGradEXT textureGrad"].join(`
`)+`
`+m);const M=_+p+o,y=_+m+a,T=pc(s,s.VERTEX_SHADER,M),A=pc(s,s.FRAGMENT_SHADER,y);s.attachShader(x,T),s.attachShader(x,A),e.index0AttributeName!==void 0?s.bindAttribLocation(x,0,e.index0AttributeName):e.morphTargets===!0&&s.bindAttribLocation(x,0,"position"),s.linkProgram(x);function C(P){if(i.debug.checkShaderErrors){const D=s.getProgramInfoLog(x)||"",k=s.getShaderInfoLog(T)||"",V=s.getShaderInfoLog(A)||"",N=D.trim(),I=k.trim(),U=V.trim();let W=!0,K=!0;if(s.getProgramParameter(x,s.LINK_STATUS)===!1)if(W=!1,typeof i.debug.onShaderError=="function")i.debug.onShaderError(s,x,T,A);else{const j=gc(s,T,"vertex"),ut=gc(s,A,"fragment");Me("THREE.WebGLProgram: Shader Error "+s.getError()+" - VALIDATE_STATUS "+s.getProgramParameter(x,s.VALIDATE_STATUS)+`

Material Name: `+P.name+`
Material Type: `+P.type+`

Program Info Log: `+N+`
`+j+`
`+ut)}else N!==""?le("WebGLProgram: Program Info Log:",N):(I===""||U==="")&&(K=!1);K&&(P.diagnostics={runnable:W,programLog:N,vertexShader:{log:I,prefix:p},fragmentShader:{log:U,prefix:m}})}s.deleteShader(T),s.deleteShader(A),v=new yo(s,x),b=_m(s,x)}let v;this.getUniforms=function(){return v===void 0&&C(this),v};let b;this.getAttributes=function(){return b===void 0&&C(this),b};let F=e.rendererExtensionParallelShaderCompile===!1;return this.isReady=function(){return F===!1&&(F=s.getProgramParameter(x,lm)),F},this.destroy=function(){n.releaseStatesOfProgram(this),s.deleteProgram(x),this.program=void 0},this.type=e.shaderType,this.name=e.shaderName,this.id=cm++,this.cacheKey=t,this.usedTimes=1,this.program=x,this.vertexShader=T,this.fragmentShader=A,this}let Um=0;class Nm{constructor(){this.shaderCache=new Map,this.materialCache=new Map}update(t){const e=t.vertexShader,n=t.fragmentShader,s=this._getShaderStage(e),r=this._getShaderStage(n),o=this._getShaderCacheForMaterial(t);return o.has(s)===!1&&(o.add(s),s.usedTimes++),o.has(r)===!1&&(o.add(r),r.usedTimes++),this}remove(t){const e=this.materialCache.get(t);for(const n of e)n.usedTimes--,n.usedTimes===0&&this.shaderCache.delete(n.code);return this.materialCache.delete(t),this}getVertexShaderID(t){return this._getShaderStage(t.vertexShader).id}getFragmentShaderID(t){return this._getShaderStage(t.fragmentShader).id}dispose(){this.shaderCache.clear(),this.materialCache.clear()}_getShaderCacheForMaterial(t){const e=this.materialCache;let n=e.get(t);return n===void 0&&(n=new Set,e.set(t,n)),n}_getShaderStage(t){const e=this.shaderCache;let n=e.get(t);return n===void 0&&(n=new Fm(t),e.set(t,n)),n}}class Fm{constructor(t){this.id=Um++,this.code=t,this.usedTimes=0}}function Om(i,t,e,n,s,r){const o=new fh,a=new Nm,l=new Set,c=[],h=new Map,f=n.logarithmicDepthBuffer;let u=n.precision;const d={MeshDepthMaterial:"depth",MeshDistanceMaterial:"distance",MeshNormalMaterial:"normal",MeshBasicMaterial:"basic",MeshLambertMaterial:"lambert",MeshPhongMaterial:"phong",MeshToonMaterial:"toon",MeshStandardMaterial:"physical",MeshPhysicalMaterial:"physical",MeshMatcapMaterial:"matcap",LineBasicMaterial:"basic",LineDashedMaterial:"dashed",PointsMaterial:"points",ShadowMaterial:"shadow",SpriteMaterial:"sprite"};function g(v){return l.add(v),v===0?"uv":`uv${v}`}function x(v,b,F,P,D){const k=P.fog,V=D.geometry,N=v.isMeshStandardMaterial||v.isMeshLambertMaterial||v.isMeshPhongMaterial?P.environment:null,I=v.isMeshStandardMaterial||v.isMeshLambertMaterial&&!v.envMap||v.isMeshPhongMaterial&&!v.envMap,U=t.get(v.envMap||N,I),W=U&&U.mapping===Bo?U.image.height:null,K=d[v.type];v.precision!==null&&(u=n.getMaxPrecision(v.precision),u!==v.precision&&le("WebGLProgram.getParameters:",v.precision,"not supported, using",u,"instead."));const j=V.morphAttributes.position||V.morphAttributes.normal||V.morphAttributes.color,ut=j!==void 0?j.length:0;let xt=0;V.morphAttributes.position!==void 0&&(xt=1),V.morphAttributes.normal!==void 0&&(xt=2),V.morphAttributes.color!==void 0&&(xt=3);let Ct,Lt,Yt,ot;if(K){const ce=Zn[K];Ct=ce.vertexShader,Lt=ce.fragmentShader}else Ct=v.vertexShader,Lt=v.fragmentShader,a.update(v),Yt=a.getVertexShaderID(v),ot=a.getFragmentShaderID(v);const pt=i.getRenderTarget(),vt=i.state.buffers.depth.getReversed(),Ut=D.isInstancedMesh===!0,q=D.isBatchedMesh===!0,H=!!v.map,mt=!!v.matcap,dt=!!U,J=!!v.aoMap,at=!!v.lightMap,Q=!!v.bumpMap,lt=!!v.normalMap,R=!!v.displacementMap,yt=!!v.emissiveMap,L=!!v.metalnessMap,$=!!v.roughnessMap,B=v.anisotropy>0,w=v.clearcoat>0,S=v.dispersion>0,z=v.iridescence>0,Z=v.sheen>0,tt=v.transmission>0,ct=B&&!!v.anisotropyMap,gt=w&&!!v.clearcoatMap,_t=w&&!!v.clearcoatNormalMap,Dt=w&&!!v.clearcoatRoughnessMap,Bt=z&&!!v.iridescenceMap,St=z&&!!v.iridescenceThicknessMap,ht=Z&&!!v.sheenColorMap,It=Z&&!!v.sheenRoughnessMap,kt=!!v.specularMap,Ft=!!v.specularColorMap,Xt=!!v.specularIntensityMap,Y=tt&&!!v.transmissionMap,Pt=tt&&!!v.thicknessMap,Et=!!v.gradientMap,Ot=!!v.alphaMap,bt=v.alphaTest>0,ft=!!v.alphaHash,zt=!!v.extensions;let se=Qn;v.toneMapped&&(pt===null||pt.isXRRenderTarget===!0)&&(se=i.toneMapping);const ue={shaderID:K,shaderType:v.type,shaderName:v.name,vertexShader:Ct,fragmentShader:Lt,defines:v.defines,customVertexShaderID:Yt,customFragmentShaderID:ot,isRawShaderMaterial:v.isRawShaderMaterial===!0,glslVersion:v.glslVersion,precision:u,batching:q,batchingColor:q&&D._colorsTexture!==null,instancing:Ut,instancingColor:Ut&&D.instanceColor!==null,instancingMorph:Ut&&D.morphTexture!==null,outputColorSpace:pt===null?i.outputColorSpace:pt.isXRRenderTarget===!0?pt.texture.colorSpace:zs,alphaToCoverage:!!v.alphaToCoverage,map:H,matcap:mt,envMap:dt,envMapMode:dt&&U.mapping,envMapCubeUVHeight:W,aoMap:J,lightMap:at,bumpMap:Q,normalMap:lt,displacementMap:R,emissiveMap:yt,normalMapObjectSpace:lt&&v.normalMapType===Eu,normalMapTangentSpace:lt&&v.normalMapType===ch,metalnessMap:L,roughnessMap:$,anisotropy:B,anisotropyMap:ct,clearcoat:w,clearcoatMap:gt,clearcoatNormalMap:_t,clearcoatRoughnessMap:Dt,dispersion:S,iridescence:z,iridescenceMap:Bt,iridescenceThicknessMap:St,sheen:Z,sheenColorMap:ht,sheenRoughnessMap:It,specularMap:kt,specularColorMap:Ft,specularIntensityMap:Xt,transmission:tt,transmissionMap:Y,thicknessMap:Pt,gradientMap:Et,opaque:v.transparent===!1&&v.blending===Ps&&v.alphaToCoverage===!1,alphaMap:Ot,alphaTest:bt,alphaHash:ft,combine:v.combine,mapUv:H&&g(v.map.channel),aoMapUv:J&&g(v.aoMap.channel),lightMapUv:at&&g(v.lightMap.channel),bumpMapUv:Q&&g(v.bumpMap.channel),normalMapUv:lt&&g(v.normalMap.channel),displacementMapUv:R&&g(v.displacementMap.channel),emissiveMapUv:yt&&g(v.emissiveMap.channel),metalnessMapUv:L&&g(v.metalnessMap.channel),roughnessMapUv:$&&g(v.roughnessMap.channel),anisotropyMapUv:ct&&g(v.anisotropyMap.channel),clearcoatMapUv:gt&&g(v.clearcoatMap.channel),clearcoatNormalMapUv:_t&&g(v.clearcoatNormalMap.channel),clearcoatRoughnessMapUv:Dt&&g(v.clearcoatRoughnessMap.channel),iridescenceMapUv:Bt&&g(v.iridescenceMap.channel),iridescenceThicknessMapUv:St&&g(v.iridescenceThicknessMap.channel),sheenColorMapUv:ht&&g(v.sheenColorMap.channel),sheenRoughnessMapUv:It&&g(v.sheenRoughnessMap.channel),specularMapUv:kt&&g(v.specularMap.channel),specularColorMapUv:Ft&&g(v.specularColorMap.channel),specularIntensityMapUv:Xt&&g(v.specularIntensityMap.channel),transmissionMapUv:Y&&g(v.transmissionMap.channel),thicknessMapUv:Pt&&g(v.thicknessMap.channel),alphaMapUv:Ot&&g(v.alphaMap.channel),vertexTangents:!!V.attributes.tangent&&(lt||B),vertexColors:v.vertexColors,vertexAlphas:v.vertexColors===!0&&!!V.attributes.color&&V.attributes.color.itemSize===4,pointsUvs:D.isPoints===!0&&!!V.attributes.uv&&(H||Ot),fog:!!k,useFog:v.fog===!0,fogExp2:!!k&&k.isFogExp2,flatShading:v.wireframe===!1&&(v.flatShading===!0||V.attributes.normal===void 0&&lt===!1&&(v.isMeshLambertMaterial||v.isMeshPhongMaterial||v.isMeshStandardMaterial||v.isMeshPhysicalMaterial)),sizeAttenuation:v.sizeAttenuation===!0,logarithmicDepthBuffer:f,reversedDepthBuffer:vt,skinning:D.isSkinnedMesh===!0,morphTargets:V.morphAttributes.position!==void 0,morphNormals:V.morphAttributes.normal!==void 0,morphColors:V.morphAttributes.color!==void 0,morphTargetsCount:ut,morphTextureStride:xt,numDirLights:b.directional.length,numPointLights:b.point.length,numSpotLights:b.spot.length,numSpotLightMaps:b.spotLightMap.length,numRectAreaLights:b.rectArea.length,numHemiLights:b.hemi.length,numDirLightShadows:b.directionalShadowMap.length,numPointLightShadows:b.pointShadowMap.length,numSpotLightShadows:b.spotShadowMap.length,numSpotLightShadowsWithMaps:b.numSpotLightShadowsWithMaps,numLightProbes:b.numLightProbes,numClippingPlanes:r.numPlanes,numClipIntersection:r.numIntersection,dithering:v.dithering,shadowMapEnabled:i.shadowMap.enabled&&F.length>0,shadowMapType:i.shadowMap.type,toneMapping:se,decodeVideoTexture:H&&v.map.isVideoTexture===!0&&ye.getTransfer(v.map.colorSpace)===we,decodeVideoTextureEmissive:yt&&v.emissiveMap.isVideoTexture===!0&&ye.getTransfer(v.emissiveMap.colorSpace)===we,premultipliedAlpha:v.premultipliedAlpha,doubleSided:v.side===Fe,flipSided:v.side===vn,useDepthPacking:v.depthPacking>=0,depthPacking:v.depthPacking||0,index0AttributeName:v.index0AttributeName,extensionClipCullDistance:zt&&v.extensions.clipCullDistance===!0&&e.has("WEBGL_clip_cull_distance"),extensionMultiDraw:(zt&&v.extensions.multiDraw===!0||q)&&e.has("WEBGL_multi_draw"),rendererExtensionParallelShaderCompile:e.has("KHR_parallel_shader_compile"),customProgramCacheKey:v.customProgramCacheKey()};return ue.vertexUv1s=l.has(1),ue.vertexUv2s=l.has(2),ue.vertexUv3s=l.has(3),l.clear(),ue}function p(v){const b=[];if(v.shaderID?b.push(v.shaderID):(b.push(v.customVertexShaderID),b.push(v.customFragmentShaderID)),v.defines!==void 0)for(const F in v.defines)b.push(F),b.push(v.defines[F]);return v.isRawShaderMaterial===!1&&(m(b,v),_(b,v),b.push(i.outputColorSpace)),b.push(v.customProgramCacheKey),b.join()}function m(v,b){v.push(b.precision),v.push(b.outputColorSpace),v.push(b.envMapMode),v.push(b.envMapCubeUVHeight),v.push(b.mapUv),v.push(b.alphaMapUv),v.push(b.lightMapUv),v.push(b.aoMapUv),v.push(b.bumpMapUv),v.push(b.normalMapUv),v.push(b.displacementMapUv),v.push(b.emissiveMapUv),v.push(b.metalnessMapUv),v.push(b.roughnessMapUv),v.push(b.anisotropyMapUv),v.push(b.clearcoatMapUv),v.push(b.clearcoatNormalMapUv),v.push(b.clearcoatRoughnessMapUv),v.push(b.iridescenceMapUv),v.push(b.iridescenceThicknessMapUv),v.push(b.sheenColorMapUv),v.push(b.sheenRoughnessMapUv),v.push(b.specularMapUv),v.push(b.specularColorMapUv),v.push(b.specularIntensityMapUv),v.push(b.transmissionMapUv),v.push(b.thicknessMapUv),v.push(b.combine),v.push(b.fogExp2),v.push(b.sizeAttenuation),v.push(b.morphTargetsCount),v.push(b.morphAttributeCount),v.push(b.numDirLights),v.push(b.numPointLights),v.push(b.numSpotLights),v.push(b.numSpotLightMaps),v.push(b.numHemiLights),v.push(b.numRectAreaLights),v.push(b.numDirLightShadows),v.push(b.numPointLightShadows),v.push(b.numSpotLightShadows),v.push(b.numSpotLightShadowsWithMaps),v.push(b.numLightProbes),v.push(b.shadowMapType),v.push(b.toneMapping),v.push(b.numClippingPlanes),v.push(b.numClipIntersection),v.push(b.depthPacking)}function _(v,b){o.disableAll(),b.instancing&&o.enable(0),b.instancingColor&&o.enable(1),b.instancingMorph&&o.enable(2),b.matcap&&o.enable(3),b.envMap&&o.enable(4),b.normalMapObjectSpace&&o.enable(5),b.normalMapTangentSpace&&o.enable(6),b.clearcoat&&o.enable(7),b.iridescence&&o.enable(8),b.alphaTest&&o.enable(9),b.vertexColors&&o.enable(10),b.vertexAlphas&&o.enable(11),b.vertexUv1s&&o.enable(12),b.vertexUv2s&&o.enable(13),b.vertexUv3s&&o.enable(14),b.vertexTangents&&o.enable(15),b.anisotropy&&o.enable(16),b.alphaHash&&o.enable(17),b.batching&&o.enable(18),b.dispersion&&o.enable(19),b.batchingColor&&o.enable(20),b.gradientMap&&o.enable(21),v.push(o.mask),o.disableAll(),b.fog&&o.enable(0),b.useFog&&o.enable(1),b.flatShading&&o.enable(2),b.logarithmicDepthBuffer&&o.enable(3),b.reversedDepthBuffer&&o.enable(4),b.skinning&&o.enable(5),b.morphTargets&&o.enable(6),b.morphNormals&&o.enable(7),b.morphColors&&o.enable(8),b.premultipliedAlpha&&o.enable(9),b.shadowMapEnabled&&o.enable(10),b.doubleSided&&o.enable(11),b.flipSided&&o.enable(12),b.useDepthPacking&&o.enable(13),b.dithering&&o.enable(14),b.transmission&&o.enable(15),b.sheen&&o.enable(16),b.opaque&&o.enable(17),b.pointsUvs&&o.enable(18),b.decodeVideoTexture&&o.enable(19),b.decodeVideoTextureEmissive&&o.enable(20),b.alphaToCoverage&&o.enable(21),v.push(o.mask)}function M(v){const b=d[v.type];let F;if(b){const P=Zn[b];F=i1.clone(P.uniforms)}else F=v.uniforms;return F}function y(v,b){let F=h.get(b);return F!==void 0?++F.usedTimes:(F=new Im(i,b,v,s),c.push(F),h.set(b,F)),F}function T(v){if(--v.usedTimes===0){const b=c.indexOf(v);c[b]=c[c.length-1],c.pop(),h.delete(v.cacheKey),v.destroy()}}function A(v){a.remove(v)}function C(){a.dispose()}return{getParameters:x,getProgramCacheKey:p,getUniforms:M,acquireProgram:y,releaseProgram:T,releaseShaderCache:A,programs:c,dispose:C}}function zm(){let i=new WeakMap;function t(o){return i.has(o)}function e(o){let a=i.get(o);return a===void 0&&(a={},i.set(o,a)),a}function n(o){i.delete(o)}function s(o,a,l){i.get(o)[a]=l}function r(){i=new WeakMap}return{has:t,get:e,remove:n,update:s,dispose:r}}function Bm(i,t){return i.groupOrder!==t.groupOrder?i.groupOrder-t.groupOrder:i.renderOrder!==t.renderOrder?i.renderOrder-t.renderOrder:i.material.id!==t.material.id?i.material.id-t.material.id:i.materialVariant!==t.materialVariant?i.materialVariant-t.materialVariant:i.z!==t.z?i.z-t.z:i.id-t.id}function yc(i,t){return i.groupOrder!==t.groupOrder?i.groupOrder-t.groupOrder:i.renderOrder!==t.renderOrder?i.renderOrder-t.renderOrder:i.z!==t.z?t.z-i.z:i.id-t.id}function Sc(){const i=[];let t=0;const e=[],n=[],s=[];function r(){t=0,e.length=0,n.length=0,s.length=0}function o(u){let d=0;return u.isInstancedMesh&&(d+=2),u.isSkinnedMesh&&(d+=1),d}function a(u,d,g,x,p,m){let _=i[t];return _===void 0?(_={id:u.id,object:u,geometry:d,material:g,materialVariant:o(u),groupOrder:x,renderOrder:u.renderOrder,z:p,group:m},i[t]=_):(_.id=u.id,_.object=u,_.geometry=d,_.material=g,_.materialVariant=o(u),_.groupOrder=x,_.renderOrder=u.renderOrder,_.z=p,_.group=m),t++,_}function l(u,d,g,x,p,m){const _=a(u,d,g,x,p,m);g.transmission>0?n.push(_):g.transparent===!0?s.push(_):e.push(_)}function c(u,d,g,x,p,m){const _=a(u,d,g,x,p,m);g.transmission>0?n.unshift(_):g.transparent===!0?s.unshift(_):e.unshift(_)}function h(u,d){e.length>1&&e.sort(u||Bm),n.length>1&&n.sort(d||yc),s.length>1&&s.sort(d||yc)}function f(){for(let u=t,d=i.length;u<d;u++){const g=i[u];if(g.id===null)break;g.id=null,g.object=null,g.geometry=null,g.material=null,g.group=null}}return{opaque:e,transmissive:n,transparent:s,init:r,push:l,unshift:c,finish:f,sort:h}}function km(){let i=new WeakMap;function t(n,s){const r=i.get(n);let o;return r===void 0?(o=new Sc,i.set(n,[o])):s>=r.length?(o=new Sc,r.push(o)):o=r[s],o}function e(){i=new WeakMap}return{get:t,dispose:e}}function Vm(){const i={};return{get:function(t){if(i[t.id]!==void 0)return i[t.id];let e;switch(t.type){case"DirectionalLight":e={direction:new O,color:new oe};break;case"SpotLight":e={position:new O,direction:new O,color:new oe,distance:0,coneCos:0,penumbraCos:0,decay:0};break;case"PointLight":e={position:new O,color:new oe,distance:0,decay:0};break;case"HemisphereLight":e={direction:new O,skyColor:new oe,groundColor:new oe};break;case"RectAreaLight":e={color:new oe,position:new O,halfWidth:new O,halfHeight:new O};break}return i[t.id]=e,e}}}function Gm(){const i={};return{get:function(t){if(i[t.id]!==void 0)return i[t.id];let e;switch(t.type){case"DirectionalLight":e={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Tt};break;case"SpotLight":e={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Tt};break;case"PointLight":e={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Tt,shadowCameraNear:1,shadowCameraFar:1e3};break}return i[t.id]=e,e}}}let Hm=0;function Wm(i,t){return(t.castShadow?2:0)-(i.castShadow?2:0)+(t.map?1:0)-(i.map?1:0)}function Xm(i){const t=new Vm,e=Gm(),n={version:0,hash:{directionalLength:-1,pointLength:-1,spotLength:-1,rectAreaLength:-1,hemiLength:-1,numDirectionalShadows:-1,numPointShadows:-1,numSpotShadows:-1,numSpotMaps:-1,numLightProbes:-1},ambient:[0,0,0],probe:[],directional:[],directionalShadow:[],directionalShadowMap:[],directionalShadowMatrix:[],spot:[],spotLightMap:[],spotShadow:[],spotShadowMap:[],spotLightMatrix:[],rectArea:[],rectAreaLTC1:null,rectAreaLTC2:null,point:[],pointShadow:[],pointShadowMap:[],pointShadowMatrix:[],hemi:[],numSpotLightShadowsWithMaps:0,numLightProbes:0};for(let c=0;c<9;c++)n.probe.push(new O);const s=new O,r=new Ee,o=new Ee;function a(c){let h=0,f=0,u=0;for(let b=0;b<9;b++)n.probe[b].set(0,0,0);let d=0,g=0,x=0,p=0,m=0,_=0,M=0,y=0,T=0,A=0,C=0;c.sort(Wm);for(let b=0,F=c.length;b<F;b++){const P=c[b],D=P.color,k=P.intensity,V=P.distance;let N=null;if(P.shadow&&P.shadow.map&&(P.shadow.map.texture.format===Os?N=P.shadow.map.texture:N=P.shadow.map.depthTexture||P.shadow.map.texture),P.isAmbientLight)h+=D.r*k,f+=D.g*k,u+=D.b*k;else if(P.isLightProbe){for(let I=0;I<9;I++)n.probe[I].addScaledVector(P.sh.coefficients[I],k);C++}else if(P.isDirectionalLight){const I=t.get(P);if(I.color.copy(P.color).multiplyScalar(P.intensity),P.castShadow){const U=P.shadow,W=e.get(P);W.shadowIntensity=U.intensity,W.shadowBias=U.bias,W.shadowNormalBias=U.normalBias,W.shadowRadius=U.radius,W.shadowMapSize=U.mapSize,n.directionalShadow[d]=W,n.directionalShadowMap[d]=N,n.directionalShadowMatrix[d]=P.shadow.matrix,_++}n.directional[d]=I,d++}else if(P.isSpotLight){const I=t.get(P);I.position.setFromMatrixPosition(P.matrixWorld),I.color.copy(D).multiplyScalar(k),I.distance=V,I.coneCos=Math.cos(P.angle),I.penumbraCos=Math.cos(P.angle*(1-P.penumbra)),I.decay=P.decay,n.spot[x]=I;const U=P.shadow;if(P.map&&(n.spotLightMap[T]=P.map,T++,U.updateMatrices(P),P.castShadow&&A++),n.spotLightMatrix[x]=U.matrix,P.castShadow){const W=e.get(P);W.shadowIntensity=U.intensity,W.shadowBias=U.bias,W.shadowNormalBias=U.normalBias,W.shadowRadius=U.radius,W.shadowMapSize=U.mapSize,n.spotShadow[x]=W,n.spotShadowMap[x]=N,y++}x++}else if(P.isRectAreaLight){const I=t.get(P);I.color.copy(D).multiplyScalar(k),I.halfWidth.set(P.width*.5,0,0),I.halfHeight.set(0,P.height*.5,0),n.rectArea[p]=I,p++}else if(P.isPointLight){const I=t.get(P);if(I.color.copy(P.color).multiplyScalar(P.intensity),I.distance=P.distance,I.decay=P.decay,P.castShadow){const U=P.shadow,W=e.get(P);W.shadowIntensity=U.intensity,W.shadowBias=U.bias,W.shadowNormalBias=U.normalBias,W.shadowRadius=U.radius,W.shadowMapSize=U.mapSize,W.shadowCameraNear=U.camera.near,W.shadowCameraFar=U.camera.far,n.pointShadow[g]=W,n.pointShadowMap[g]=N,n.pointShadowMatrix[g]=P.shadow.matrix,M++}n.point[g]=I,g++}else if(P.isHemisphereLight){const I=t.get(P);I.skyColor.copy(P.color).multiplyScalar(k),I.groundColor.copy(P.groundColor).multiplyScalar(k),n.hemi[m]=I,m++}}p>0&&(i.has("OES_texture_float_linear")===!0?(n.rectAreaLTC1=Wt.LTC_FLOAT_1,n.rectAreaLTC2=Wt.LTC_FLOAT_2):(n.rectAreaLTC1=Wt.LTC_HALF_1,n.rectAreaLTC2=Wt.LTC_HALF_2)),n.ambient[0]=h,n.ambient[1]=f,n.ambient[2]=u;const v=n.hash;(v.directionalLength!==d||v.pointLength!==g||v.spotLength!==x||v.rectAreaLength!==p||v.hemiLength!==m||v.numDirectionalShadows!==_||v.numPointShadows!==M||v.numSpotShadows!==y||v.numSpotMaps!==T||v.numLightProbes!==C)&&(n.directional.length=d,n.spot.length=x,n.rectArea.length=p,n.point.length=g,n.hemi.length=m,n.directionalShadow.length=_,n.directionalShadowMap.length=_,n.pointShadow.length=M,n.pointShadowMap.length=M,n.spotShadow.length=y,n.spotShadowMap.length=y,n.directionalShadowMatrix.length=_,n.pointShadowMatrix.length=M,n.spotLightMatrix.length=y+T-A,n.spotLightMap.length=T,n.numSpotLightShadowsWithMaps=A,n.numLightProbes=C,v.directionalLength=d,v.pointLength=g,v.spotLength=x,v.rectAreaLength=p,v.hemiLength=m,v.numDirectionalShadows=_,v.numPointShadows=M,v.numSpotShadows=y,v.numSpotMaps=T,v.numLightProbes=C,n.version=Hm++)}function l(c,h){let f=0,u=0,d=0,g=0,x=0;const p=h.matrixWorldInverse;for(let m=0,_=c.length;m<_;m++){const M=c[m];if(M.isDirectionalLight){const y=n.directional[f];y.direction.setFromMatrixPosition(M.matrixWorld),s.setFromMatrixPosition(M.target.matrixWorld),y.direction.sub(s),y.direction.transformDirection(p),f++}else if(M.isSpotLight){const y=n.spot[d];y.position.setFromMatrixPosition(M.matrixWorld),y.position.applyMatrix4(p),y.direction.setFromMatrixPosition(M.matrixWorld),s.setFromMatrixPosition(M.target.matrixWorld),y.direction.sub(s),y.direction.transformDirection(p),d++}else if(M.isRectAreaLight){const y=n.rectArea[g];y.position.setFromMatrixPosition(M.matrixWorld),y.position.applyMatrix4(p),o.identity(),r.copy(M.matrixWorld),r.premultiply(p),o.extractRotation(r),y.halfWidth.set(M.width*.5,0,0),y.halfHeight.set(0,M.height*.5,0),y.halfWidth.applyMatrix4(o),y.halfHeight.applyMatrix4(o),g++}else if(M.isPointLight){const y=n.point[u];y.position.setFromMatrixPosition(M.matrixWorld),y.position.applyMatrix4(p),u++}else if(M.isHemisphereLight){const y=n.hemi[x];y.direction.setFromMatrixPosition(M.matrixWorld),y.direction.transformDirection(p),x++}}}return{setup:a,setupView:l,state:n}}function bc(i){const t=new Xm(i),e=[],n=[];function s(h){c.camera=h,e.length=0,n.length=0}function r(h){e.push(h)}function o(h){n.push(h)}function a(){t.setup(e)}function l(h){t.setupView(e,h)}const c={lightsArray:e,shadowsArray:n,camera:null,lights:t,transmissionRenderTarget:{}};return{init:s,state:c,setupLights:a,setupLightsView:l,pushLight:r,pushShadow:o}}function qm(i){let t=new WeakMap;function e(s,r=0){const o=t.get(s);let a;return o===void 0?(a=new bc(i),t.set(s,[a])):r>=o.length?(a=new bc(i),o.push(a)):a=o[r],a}function n(){t=new WeakMap}return{get:e,dispose:n}}const Ym=`void main() {
	gl_Position = vec4( position, 1.0 );
}`,jm=`uniform sampler2D shadow_pass;
uniform vec2 resolution;
uniform float radius;
void main() {
	const float samples = float( VSM_SAMPLES );
	float mean = 0.0;
	float squared_mean = 0.0;
	float uvStride = samples <= 1.0 ? 0.0 : 2.0 / ( samples - 1.0 );
	float uvStart = samples <= 1.0 ? 0.0 : - 1.0;
	for ( float i = 0.0; i < samples; i ++ ) {
		float uvOffset = uvStart + i * uvStride;
		#ifdef HORIZONTAL_PASS
			vec2 distribution = texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( uvOffset, 0.0 ) * radius ) / resolution ).rg;
			mean += distribution.x;
			squared_mean += distribution.y * distribution.y + distribution.x * distribution.x;
		#else
			float depth = texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( 0.0, uvOffset ) * radius ) / resolution ).r;
			mean += depth;
			squared_mean += depth * depth;
		#endif
	}
	mean = mean / samples;
	squared_mean = squared_mean / samples;
	float std_dev = sqrt( max( 0.0, squared_mean - mean * mean ) );
	gl_FragColor = vec4( mean, std_dev, 0.0, 1.0 );
}`,Zm=[new O(1,0,0),new O(-1,0,0),new O(0,1,0),new O(0,-1,0),new O(0,0,1),new O(0,0,-1)],Km=[new O(0,-1,0),new O(0,-1,0),new O(0,0,1),new O(0,0,-1),new O(0,-1,0),new O(0,-1,0)],wc=new Ee,ir=new O,Ra=new O;function Jm(i,t,e){let n=new $0;const s=new Tt,r=new Tt,o=new Be,a=new a1,l=new l1,c={},h=e.maxTextureSize,f={[Oi]:vn,[vn]:Oi,[Fe]:Fe},u=new fn({defines:{VSM_SAMPLES:8},uniforms:{shadow_pass:{value:null},resolution:{value:new Tt},radius:{value:4}},vertexShader:Ym,fragmentShader:jm}),d=u.clone();d.defines.HORIZONTAL_PASS=1;const g=new _e;g.setAttribute("position",new wn(new Float32Array([-1,-1,.5,3,-1,.5,-1,3,.5]),3));const x=new xe(g,u),p=this;this.enabled=!1,this.autoUpdate=!0,this.needsUpdate=!1,this.type=pr;let m=this.type;this.render=function(A,C,v){if(p.enabled===!1||p.autoUpdate===!1&&p.needsUpdate===!1||A.length===0)return;this.type===nu&&(le("WebGLShadowMap: PCFSoftShadowMap has been deprecated. Using PCFShadowMap instead."),this.type=pr);const b=i.getRenderTarget(),F=i.getActiveCubeFace(),P=i.getActiveMipmapLevel(),D=i.state;D.setBlending(xi),D.buffers.depth.getReversed()===!0?D.buffers.color.setClear(0,0,0,0):D.buffers.color.setClear(1,1,1,1),D.buffers.depth.setTest(!0),D.setScissorTest(!1);const k=m!==this.type;k&&C.traverse(function(V){V.material&&(Array.isArray(V.material)?V.material.forEach(N=>N.needsUpdate=!0):V.material.needsUpdate=!0)});for(let V=0,N=A.length;V<N;V++){const I=A[V],U=I.shadow;if(U===void 0){le("WebGLShadowMap:",I,"has no shadow.");continue}if(U.autoUpdate===!1&&U.needsUpdate===!1)continue;s.copy(U.mapSize);const W=U.getFrameExtents();s.multiply(W),r.copy(U.mapSize),(s.x>h||s.y>h)&&(s.x>h&&(r.x=Math.floor(h/W.x),s.x=r.x*W.x,U.mapSize.x=r.x),s.y>h&&(r.y=Math.floor(h/W.y),s.y=r.y*W.y,U.mapSize.y=r.y));const K=i.state.buffers.depth.getReversed();if(U.camera._reversedDepth=K,U.map===null||k===!0){if(U.map!==null&&(U.map.depthTexture!==null&&(U.map.depthTexture.dispose(),U.map.depthTexture=null),U.map.dispose()),this.type===lr){if(I.isPointLight){le("WebGLShadowMap: VSM shadow maps are not supported for PointLights. Use PCF or BasicShadowMap instead.");continue}U.map=new ti(s.x,s.y,{format:Os,type:vi,minFilter:Ke,magFilter:Ke,generateMipmaps:!1}),U.map.texture.name=I.name+".shadowMap",U.map.depthTexture=new Tr(s.x,s.y,Xn),U.map.depthTexture.name=I.name+".shadowMapDepth",U.map.depthTexture.format=Mi,U.map.depthTexture.compareFunction=null,U.map.depthTexture.minFilter=on,U.map.depthTexture.magFilter=on}else I.isPointLight?(U.map=new Uh(s.x),U.map.depthTexture=new wf(s.x,ei)):(U.map=new ti(s.x,s.y),U.map.depthTexture=new Tr(s.x,s.y,ei)),U.map.depthTexture.name=I.name+".shadowMap",U.map.depthTexture.format=Mi,this.type===pr?(U.map.depthTexture.compareFunction=K?j0:Y0,U.map.depthTexture.minFilter=Ke,U.map.depthTexture.magFilter=Ke):(U.map.depthTexture.compareFunction=null,U.map.depthTexture.minFilter=on,U.map.depthTexture.magFilter=on);U.camera.updateProjectionMatrix()}const j=U.map.isWebGLCubeRenderTarget?6:1;for(let ut=0;ut<j;ut++){if(U.map.isWebGLCubeRenderTarget)i.setRenderTarget(U.map,ut),i.clear();else{ut===0&&(i.setRenderTarget(U.map),i.clear());const xt=U.getViewport(ut);o.set(r.x*xt.x,r.y*xt.y,r.x*xt.z,r.y*xt.w),D.viewport(o)}if(I.isPointLight){const xt=U.camera,Ct=U.matrix,Lt=I.distance||xt.far;Lt!==xt.far&&(xt.far=Lt,xt.updateProjectionMatrix()),ir.setFromMatrixPosition(I.matrixWorld),xt.position.copy(ir),Ra.copy(xt.position),Ra.add(Zm[ut]),xt.up.copy(Km[ut]),xt.lookAt(Ra),xt.updateMatrixWorld(),Ct.makeTranslation(-ir.x,-ir.y,-ir.z),wc.multiplyMatrices(xt.projectionMatrix,xt.matrixWorldInverse),U._frustum.setFromProjectionMatrix(wc,xt.coordinateSystem,xt.reversedDepth)}else U.updateMatrices(I);n=U.getFrustum(),y(C,v,U.camera,I,this.type)}U.isPointLightShadow!==!0&&this.type===lr&&_(U,v),U.needsUpdate=!1}m=this.type,p.needsUpdate=!1,i.setRenderTarget(b,F,P)};function _(A,C){const v=t.update(x);u.defines.VSM_SAMPLES!==A.blurSamples&&(u.defines.VSM_SAMPLES=A.blurSamples,d.defines.VSM_SAMPLES=A.blurSamples,u.needsUpdate=!0,d.needsUpdate=!0),A.mapPass===null&&(A.mapPass=new ti(s.x,s.y,{format:Os,type:vi})),u.uniforms.shadow_pass.value=A.map.depthTexture,u.uniforms.resolution.value=A.mapSize,u.uniforms.radius.value=A.radius,i.setRenderTarget(A.mapPass),i.clear(),i.renderBufferDirect(C,null,v,u,x,null),d.uniforms.shadow_pass.value=A.mapPass.texture,d.uniforms.resolution.value=A.mapSize,d.uniforms.radius.value=A.radius,i.setRenderTarget(A.map),i.clear(),i.renderBufferDirect(C,null,v,d,x,null)}function M(A,C,v,b){let F=null;const P=v.isPointLight===!0?A.customDistanceMaterial:A.customDepthMaterial;if(P!==void 0)F=P;else if(F=v.isPointLight===!0?l:a,i.localClippingEnabled&&C.clipShadows===!0&&Array.isArray(C.clippingPlanes)&&C.clippingPlanes.length!==0||C.displacementMap&&C.displacementScale!==0||C.alphaMap&&C.alphaTest>0||C.map&&C.alphaTest>0||C.alphaToCoverage===!0){const D=F.uuid,k=C.uuid;let V=c[D];V===void 0&&(V={},c[D]=V);let N=V[k];N===void 0&&(N=F.clone(),V[k]=N,C.addEventListener("dispose",T)),F=N}if(F.visible=C.visible,F.wireframe=C.wireframe,b===lr?F.side=C.shadowSide!==null?C.shadowSide:C.side:F.side=C.shadowSide!==null?C.shadowSide:f[C.side],F.alphaMap=C.alphaMap,F.alphaTest=C.alphaToCoverage===!0?.5:C.alphaTest,F.map=C.map,F.clipShadows=C.clipShadows,F.clippingPlanes=C.clippingPlanes,F.clipIntersection=C.clipIntersection,F.displacementMap=C.displacementMap,F.displacementScale=C.displacementScale,F.displacementBias=C.displacementBias,F.wireframeLinewidth=C.wireframeLinewidth,F.linewidth=C.linewidth,v.isPointLight===!0&&F.isMeshDistanceMaterial===!0){const D=i.properties.get(F);D.light=v}return F}function y(A,C,v,b,F){if(A.visible===!1)return;if(A.layers.test(C.layers)&&(A.isMesh||A.isLine||A.isPoints)&&(A.castShadow||A.receiveShadow&&F===lr)&&(!A.frustumCulled||n.intersectsObject(A))){A.modelViewMatrix.multiplyMatrices(v.matrixWorldInverse,A.matrixWorld);const k=t.update(A),V=A.material;if(Array.isArray(V)){const N=k.groups;for(let I=0,U=N.length;I<U;I++){const W=N[I],K=V[W.materialIndex];if(K&&K.visible){const j=M(A,K,b,F);A.onBeforeShadow(i,A,C,v,k,j,W),i.renderBufferDirect(v,null,k,j,A,W),A.onAfterShadow(i,A,C,v,k,j,W)}}}else if(V.visible){const N=M(A,V,b,F);A.onBeforeShadow(i,A,C,v,k,N,null),i.renderBufferDirect(v,null,k,N,A,null),A.onAfterShadow(i,A,C,v,k,N,null)}}const D=A.children;for(let k=0,V=D.length;k<V;k++)y(D[k],C,v,b,F)}function T(A){A.target.removeEventListener("dispose",T);for(const v in c){const b=c[v],F=A.target.uuid;F in b&&(b[F].dispose(),delete b[F])}}}function $m(i,t){function e(){let Y=!1;const Pt=new Be;let Et=null;const Ot=new Be(0,0,0,0);return{setMask:function(bt){Et!==bt&&!Y&&(i.colorMask(bt,bt,bt,bt),Et=bt)},setLocked:function(bt){Y=bt},setClear:function(bt,ft,zt,se,ue){ue===!0&&(bt*=se,ft*=se,zt*=se),Pt.set(bt,ft,zt,se),Ot.equals(Pt)===!1&&(i.clearColor(bt,ft,zt,se),Ot.copy(Pt))},reset:function(){Y=!1,Et=null,Ot.set(-1,0,0,0)}}}function n(){let Y=!1,Pt=!1,Et=null,Ot=null,bt=null;return{setReversed:function(ft){if(Pt!==ft){const zt=t.get("EXT_clip_control");ft?zt.clipControlEXT(zt.LOWER_LEFT_EXT,zt.ZERO_TO_ONE_EXT):zt.clipControlEXT(zt.LOWER_LEFT_EXT,zt.NEGATIVE_ONE_TO_ONE_EXT),Pt=ft;const se=bt;bt=null,this.setClear(se)}},getReversed:function(){return Pt},setTest:function(ft){ft?pt(i.DEPTH_TEST):vt(i.DEPTH_TEST)},setMask:function(ft){Et!==ft&&!Y&&(i.depthMask(ft),Et=ft)},setFunc:function(ft){if(Pt&&(ft=Fu[ft]),Ot!==ft){switch(ft){case ka:i.depthFunc(i.NEVER);break;case Va:i.depthFunc(i.ALWAYS);break;case Ga:i.depthFunc(i.LESS);break;case Ns:i.depthFunc(i.LEQUAL);break;case Ha:i.depthFunc(i.EQUAL);break;case Wa:i.depthFunc(i.GEQUAL);break;case Xa:i.depthFunc(i.GREATER);break;case qa:i.depthFunc(i.NOTEQUAL);break;default:i.depthFunc(i.LEQUAL)}Ot=ft}},setLocked:function(ft){Y=ft},setClear:function(ft){bt!==ft&&(bt=ft,Pt&&(ft=1-ft),i.clearDepth(ft))},reset:function(){Y=!1,Et=null,Ot=null,bt=null,Pt=!1}}}function s(){let Y=!1,Pt=null,Et=null,Ot=null,bt=null,ft=null,zt=null,se=null,ue=null;return{setTest:function(ce){Y||(ce?pt(i.STENCIL_TEST):vt(i.STENCIL_TEST))},setMask:function(ce){Pt!==ce&&!Y&&(i.stencilMask(ce),Pt=ce)},setFunc:function(ce,ae,qe){(Et!==ce||Ot!==ae||bt!==qe)&&(i.stencilFunc(ce,ae,qe),Et=ce,Ot=ae,bt=qe)},setOp:function(ce,ae,qe){(ft!==ce||zt!==ae||se!==qe)&&(i.stencilOp(ce,ae,qe),ft=ce,zt=ae,se=qe)},setLocked:function(ce){Y=ce},setClear:function(ce){ue!==ce&&(i.clearStencil(ce),ue=ce)},reset:function(){Y=!1,Pt=null,Et=null,Ot=null,bt=null,ft=null,zt=null,se=null,ue=null}}}const r=new e,o=new n,a=new s,l=new WeakMap,c=new WeakMap;let h={},f={},u=new WeakMap,d=[],g=null,x=!1,p=null,m=null,_=null,M=null,y=null,T=null,A=null,C=new oe(0,0,0),v=0,b=!1,F=null,P=null,D=null,k=null,V=null;const N=i.getParameter(i.MAX_COMBINED_TEXTURE_IMAGE_UNITS);let I=!1,U=0;const W=i.getParameter(i.VERSION);W.indexOf("WebGL")!==-1?(U=parseFloat(/^WebGL (\d)/.exec(W)[1]),I=U>=1):W.indexOf("OpenGL ES")!==-1&&(U=parseFloat(/^OpenGL ES (\d)/.exec(W)[1]),I=U>=2);let K=null,j={};const ut=i.getParameter(i.SCISSOR_BOX),xt=i.getParameter(i.VIEWPORT),Ct=new Be().fromArray(ut),Lt=new Be().fromArray(xt);function Yt(Y,Pt,Et,Ot){const bt=new Uint8Array(4),ft=i.createTexture();i.bindTexture(Y,ft),i.texParameteri(Y,i.TEXTURE_MIN_FILTER,i.NEAREST),i.texParameteri(Y,i.TEXTURE_MAG_FILTER,i.NEAREST);for(let zt=0;zt<Et;zt++)Y===i.TEXTURE_3D||Y===i.TEXTURE_2D_ARRAY?i.texImage3D(Pt,0,i.RGBA,1,1,Ot,0,i.RGBA,i.UNSIGNED_BYTE,bt):i.texImage2D(Pt+zt,0,i.RGBA,1,1,0,i.RGBA,i.UNSIGNED_BYTE,bt);return ft}const ot={};ot[i.TEXTURE_2D]=Yt(i.TEXTURE_2D,i.TEXTURE_2D,1),ot[i.TEXTURE_CUBE_MAP]=Yt(i.TEXTURE_CUBE_MAP,i.TEXTURE_CUBE_MAP_POSITIVE_X,6),ot[i.TEXTURE_2D_ARRAY]=Yt(i.TEXTURE_2D_ARRAY,i.TEXTURE_2D_ARRAY,1,1),ot[i.TEXTURE_3D]=Yt(i.TEXTURE_3D,i.TEXTURE_3D,1,1),r.setClear(0,0,0,1),o.setClear(1),a.setClear(0),pt(i.DEPTH_TEST),o.setFunc(Ns),Q(!1),lt(dl),pt(i.CULL_FACE),J(xi);function pt(Y){h[Y]!==!0&&(i.enable(Y),h[Y]=!0)}function vt(Y){h[Y]!==!1&&(i.disable(Y),h[Y]=!1)}function Ut(Y,Pt){return f[Y]!==Pt?(i.bindFramebuffer(Y,Pt),f[Y]=Pt,Y===i.DRAW_FRAMEBUFFER&&(f[i.FRAMEBUFFER]=Pt),Y===i.FRAMEBUFFER&&(f[i.DRAW_FRAMEBUFFER]=Pt),!0):!1}function q(Y,Pt){let Et=d,Ot=!1;if(Y){Et=u.get(Pt),Et===void 0&&(Et=[],u.set(Pt,Et));const bt=Y.textures;if(Et.length!==bt.length||Et[0]!==i.COLOR_ATTACHMENT0){for(let ft=0,zt=bt.length;ft<zt;ft++)Et[ft]=i.COLOR_ATTACHMENT0+ft;Et.length=bt.length,Ot=!0}}else Et[0]!==i.BACK&&(Et[0]=i.BACK,Ot=!0);Ot&&i.drawBuffers(Et)}function H(Y){return g!==Y?(i.useProgram(Y),g=Y,!0):!1}const mt={[Yi]:i.FUNC_ADD,[su]:i.FUNC_SUBTRACT,[ru]:i.FUNC_REVERSE_SUBTRACT};mt[ou]=i.MIN,mt[au]=i.MAX;const dt={[lu]:i.ZERO,[cu]:i.ONE,[hu]:i.SRC_COLOR,[za]:i.SRC_ALPHA,[gu]:i.SRC_ALPHA_SATURATE,[pu]:i.DST_COLOR,[fu]:i.DST_ALPHA,[uu]:i.ONE_MINUS_SRC_COLOR,[Ba]:i.ONE_MINUS_SRC_ALPHA,[mu]:i.ONE_MINUS_DST_COLOR,[du]:i.ONE_MINUS_DST_ALPHA,[xu]:i.CONSTANT_COLOR,[_u]:i.ONE_MINUS_CONSTANT_COLOR,[vu]:i.CONSTANT_ALPHA,[Mu]:i.ONE_MINUS_CONSTANT_ALPHA};function J(Y,Pt,Et,Ot,bt,ft,zt,se,ue,ce){if(Y===xi){x===!0&&(vt(i.BLEND),x=!1);return}if(x===!1&&(pt(i.BLEND),x=!0),Y!==iu){if(Y!==p||ce!==b){if((m!==Yi||y!==Yi)&&(i.blendEquation(i.FUNC_ADD),m=Yi,y=Yi),ce)switch(Y){case Ps:i.blendFuncSeparate(i.ONE,i.ONE_MINUS_SRC_ALPHA,i.ONE,i.ONE_MINUS_SRC_ALPHA);break;case Oa:i.blendFunc(i.ONE,i.ONE);break;case pl:i.blendFuncSeparate(i.ZERO,i.ONE_MINUS_SRC_COLOR,i.ZERO,i.ONE);break;case ml:i.blendFuncSeparate(i.DST_COLOR,i.ONE_MINUS_SRC_ALPHA,i.ZERO,i.ONE);break;default:Me("WebGLState: Invalid blending: ",Y);break}else switch(Y){case Ps:i.blendFuncSeparate(i.SRC_ALPHA,i.ONE_MINUS_SRC_ALPHA,i.ONE,i.ONE_MINUS_SRC_ALPHA);break;case Oa:i.blendFuncSeparate(i.SRC_ALPHA,i.ONE,i.ONE,i.ONE);break;case pl:Me("WebGLState: SubtractiveBlending requires material.premultipliedAlpha = true");break;case ml:Me("WebGLState: MultiplyBlending requires material.premultipliedAlpha = true");break;default:Me("WebGLState: Invalid blending: ",Y);break}_=null,M=null,T=null,A=null,C.set(0,0,0),v=0,p=Y,b=ce}return}bt=bt||Pt,ft=ft||Et,zt=zt||Ot,(Pt!==m||bt!==y)&&(i.blendEquationSeparate(mt[Pt],mt[bt]),m=Pt,y=bt),(Et!==_||Ot!==M||ft!==T||zt!==A)&&(i.blendFuncSeparate(dt[Et],dt[Ot],dt[ft],dt[zt]),_=Et,M=Ot,T=ft,A=zt),(se.equals(C)===!1||ue!==v)&&(i.blendColor(se.r,se.g,se.b,ue),C.copy(se),v=ue),p=Y,b=!1}function at(Y,Pt){Y.side===Fe?vt(i.CULL_FACE):pt(i.CULL_FACE);let Et=Y.side===vn;Pt&&(Et=!Et),Q(Et),Y.blending===Ps&&Y.transparent===!1?J(xi):J(Y.blending,Y.blendEquation,Y.blendSrc,Y.blendDst,Y.blendEquationAlpha,Y.blendSrcAlpha,Y.blendDstAlpha,Y.blendColor,Y.blendAlpha,Y.premultipliedAlpha),o.setFunc(Y.depthFunc),o.setTest(Y.depthTest),o.setMask(Y.depthWrite),r.setMask(Y.colorWrite);const Ot=Y.stencilWrite;a.setTest(Ot),Ot&&(a.setMask(Y.stencilWriteMask),a.setFunc(Y.stencilFunc,Y.stencilRef,Y.stencilFuncMask),a.setOp(Y.stencilFail,Y.stencilZFail,Y.stencilZPass)),yt(Y.polygonOffset,Y.polygonOffsetFactor,Y.polygonOffsetUnits),Y.alphaToCoverage===!0?pt(i.SAMPLE_ALPHA_TO_COVERAGE):vt(i.SAMPLE_ALPHA_TO_COVERAGE)}function Q(Y){F!==Y&&(Y?i.frontFace(i.CW):i.frontFace(i.CCW),F=Y)}function lt(Y){Y!==tu?(pt(i.CULL_FACE),Y!==P&&(Y===dl?i.cullFace(i.BACK):Y===eu?i.cullFace(i.FRONT):i.cullFace(i.FRONT_AND_BACK))):vt(i.CULL_FACE),P=Y}function R(Y){Y!==D&&(I&&i.lineWidth(Y),D=Y)}function yt(Y,Pt,Et){Y?(pt(i.POLYGON_OFFSET_FILL),(k!==Pt||V!==Et)&&(k=Pt,V=Et,o.getReversed()&&(Pt=-Pt),i.polygonOffset(Pt,Et))):vt(i.POLYGON_OFFSET_FILL)}function L(Y){Y?pt(i.SCISSOR_TEST):vt(i.SCISSOR_TEST)}function $(Y){Y===void 0&&(Y=i.TEXTURE0+N-1),K!==Y&&(i.activeTexture(Y),K=Y)}function B(Y,Pt,Et){Et===void 0&&(K===null?Et=i.TEXTURE0+N-1:Et=K);let Ot=j[Et];Ot===void 0&&(Ot={type:void 0,texture:void 0},j[Et]=Ot),(Ot.type!==Y||Ot.texture!==Pt)&&(K!==Et&&(i.activeTexture(Et),K=Et),i.bindTexture(Y,Pt||ot[Y]),Ot.type=Y,Ot.texture=Pt)}function w(){const Y=j[K];Y!==void 0&&Y.type!==void 0&&(i.bindTexture(Y.type,null),Y.type=void 0,Y.texture=void 0)}function S(){try{i.compressedTexImage2D(...arguments)}catch(Y){Me("WebGLState:",Y)}}function z(){try{i.compressedTexImage3D(...arguments)}catch(Y){Me("WebGLState:",Y)}}function Z(){try{i.texSubImage2D(...arguments)}catch(Y){Me("WebGLState:",Y)}}function tt(){try{i.texSubImage3D(...arguments)}catch(Y){Me("WebGLState:",Y)}}function ct(){try{i.compressedTexSubImage2D(...arguments)}catch(Y){Me("WebGLState:",Y)}}function gt(){try{i.compressedTexSubImage3D(...arguments)}catch(Y){Me("WebGLState:",Y)}}function _t(){try{i.texStorage2D(...arguments)}catch(Y){Me("WebGLState:",Y)}}function Dt(){try{i.texStorage3D(...arguments)}catch(Y){Me("WebGLState:",Y)}}function Bt(){try{i.texImage2D(...arguments)}catch(Y){Me("WebGLState:",Y)}}function St(){try{i.texImage3D(...arguments)}catch(Y){Me("WebGLState:",Y)}}function ht(Y){Ct.equals(Y)===!1&&(i.scissor(Y.x,Y.y,Y.z,Y.w),Ct.copy(Y))}function It(Y){Lt.equals(Y)===!1&&(i.viewport(Y.x,Y.y,Y.z,Y.w),Lt.copy(Y))}function kt(Y,Pt){let Et=c.get(Pt);Et===void 0&&(Et=new WeakMap,c.set(Pt,Et));let Ot=Et.get(Y);Ot===void 0&&(Ot=i.getUniformBlockIndex(Pt,Y.name),Et.set(Y,Ot))}function Ft(Y,Pt){const Ot=c.get(Pt).get(Y);l.get(Pt)!==Ot&&(i.uniformBlockBinding(Pt,Ot,Y.__bindingPointIndex),l.set(Pt,Ot))}function Xt(){i.disable(i.BLEND),i.disable(i.CULL_FACE),i.disable(i.DEPTH_TEST),i.disable(i.POLYGON_OFFSET_FILL),i.disable(i.SCISSOR_TEST),i.disable(i.STENCIL_TEST),i.disable(i.SAMPLE_ALPHA_TO_COVERAGE),i.blendEquation(i.FUNC_ADD),i.blendFunc(i.ONE,i.ZERO),i.blendFuncSeparate(i.ONE,i.ZERO,i.ONE,i.ZERO),i.blendColor(0,0,0,0),i.colorMask(!0,!0,!0,!0),i.clearColor(0,0,0,0),i.depthMask(!0),i.depthFunc(i.LESS),o.setReversed(!1),i.clearDepth(1),i.stencilMask(4294967295),i.stencilFunc(i.ALWAYS,0,4294967295),i.stencilOp(i.KEEP,i.KEEP,i.KEEP),i.clearStencil(0),i.cullFace(i.BACK),i.frontFace(i.CCW),i.polygonOffset(0,0),i.activeTexture(i.TEXTURE0),i.bindFramebuffer(i.FRAMEBUFFER,null),i.bindFramebuffer(i.DRAW_FRAMEBUFFER,null),i.bindFramebuffer(i.READ_FRAMEBUFFER,null),i.useProgram(null),i.lineWidth(1),i.scissor(0,0,i.canvas.width,i.canvas.height),i.viewport(0,0,i.canvas.width,i.canvas.height),h={},K=null,j={},f={},u=new WeakMap,d=[],g=null,x=!1,p=null,m=null,_=null,M=null,y=null,T=null,A=null,C=new oe(0,0,0),v=0,b=!1,F=null,P=null,D=null,k=null,V=null,Ct.set(0,0,i.canvas.width,i.canvas.height),Lt.set(0,0,i.canvas.width,i.canvas.height),r.reset(),o.reset(),a.reset()}return{buffers:{color:r,depth:o,stencil:a},enable:pt,disable:vt,bindFramebuffer:Ut,drawBuffers:q,useProgram:H,setBlending:J,setMaterial:at,setFlipSided:Q,setCullFace:lt,setLineWidth:R,setPolygonOffset:yt,setScissorTest:L,activeTexture:$,bindTexture:B,unbindTexture:w,compressedTexImage2D:S,compressedTexImage3D:z,texImage2D:Bt,texImage3D:St,updateUBOMapping:kt,uniformBlockBinding:Ft,texStorage2D:_t,texStorage3D:Dt,texSubImage2D:Z,texSubImage3D:tt,compressedTexSubImage2D:ct,compressedTexSubImage3D:gt,scissor:ht,viewport:It,reset:Xt}}function Qm(i,t,e,n,s,r,o){const a=t.has("WEBGL_multisampled_render_to_texture")?t.get("WEBGL_multisampled_render_to_texture"):null,l=typeof navigator>"u"?!1:/OculusBrowser/g.test(navigator.userAgent),c=new Tt,h=new WeakMap;let f;const u=new WeakMap;let d=!1;try{d=typeof OffscreenCanvas<"u"&&new OffscreenCanvas(1,1).getContext("2d")!==null}catch{}function g(w,S){return d?new OffscreenCanvas(w,S):Ao("canvas")}function x(w,S,z){let Z=1;const tt=B(w);if((tt.width>z||tt.height>z)&&(Z=z/Math.max(tt.width,tt.height)),Z<1)if(typeof HTMLImageElement<"u"&&w instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&w instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&w instanceof ImageBitmap||typeof VideoFrame<"u"&&w instanceof VideoFrame){const ct=Math.floor(Z*tt.width),gt=Math.floor(Z*tt.height);f===void 0&&(f=g(ct,gt));const _t=S?g(ct,gt):f;return _t.width=ct,_t.height=gt,_t.getContext("2d").drawImage(w,0,0,ct,gt),le("WebGLRenderer: Texture has been resized from ("+tt.width+"x"+tt.height+") to ("+ct+"x"+gt+")."),_t}else return"data"in w&&le("WebGLRenderer: Image in DataTexture is too big ("+tt.width+"x"+tt.height+")."),w;return w}function p(w){return w.generateMipmaps}function m(w){i.generateMipmap(w)}function _(w){return w.isWebGLCubeRenderTarget?i.TEXTURE_CUBE_MAP:w.isWebGL3DRenderTarget?i.TEXTURE_3D:w.isWebGLArrayRenderTarget||w.isCompressedArrayTexture?i.TEXTURE_2D_ARRAY:i.TEXTURE_2D}function M(w,S,z,Z,tt=!1){if(w!==null){if(i[w]!==void 0)return i[w];le("WebGLRenderer: Attempt to use non-existing WebGL internal format '"+w+"'")}let ct=S;if(S===i.RED&&(z===i.FLOAT&&(ct=i.R32F),z===i.HALF_FLOAT&&(ct=i.R16F),z===i.UNSIGNED_BYTE&&(ct=i.R8)),S===i.RED_INTEGER&&(z===i.UNSIGNED_BYTE&&(ct=i.R8UI),z===i.UNSIGNED_SHORT&&(ct=i.R16UI),z===i.UNSIGNED_INT&&(ct=i.R32UI),z===i.BYTE&&(ct=i.R8I),z===i.SHORT&&(ct=i.R16I),z===i.INT&&(ct=i.R32I)),S===i.RG&&(z===i.FLOAT&&(ct=i.RG32F),z===i.HALF_FLOAT&&(ct=i.RG16F),z===i.UNSIGNED_BYTE&&(ct=i.RG8)),S===i.RG_INTEGER&&(z===i.UNSIGNED_BYTE&&(ct=i.RG8UI),z===i.UNSIGNED_SHORT&&(ct=i.RG16UI),z===i.UNSIGNED_INT&&(ct=i.RG32UI),z===i.BYTE&&(ct=i.RG8I),z===i.SHORT&&(ct=i.RG16I),z===i.INT&&(ct=i.RG32I)),S===i.RGB_INTEGER&&(z===i.UNSIGNED_BYTE&&(ct=i.RGB8UI),z===i.UNSIGNED_SHORT&&(ct=i.RGB16UI),z===i.UNSIGNED_INT&&(ct=i.RGB32UI),z===i.BYTE&&(ct=i.RGB8I),z===i.SHORT&&(ct=i.RGB16I),z===i.INT&&(ct=i.RGB32I)),S===i.RGBA_INTEGER&&(z===i.UNSIGNED_BYTE&&(ct=i.RGBA8UI),z===i.UNSIGNED_SHORT&&(ct=i.RGBA16UI),z===i.UNSIGNED_INT&&(ct=i.RGBA32UI),z===i.BYTE&&(ct=i.RGBA8I),z===i.SHORT&&(ct=i.RGBA16I),z===i.INT&&(ct=i.RGBA32I)),S===i.RGB&&(z===i.UNSIGNED_INT_5_9_9_9_REV&&(ct=i.RGB9_E5),z===i.UNSIGNED_INT_10F_11F_11F_REV&&(ct=i.R11F_G11F_B10F)),S===i.RGBA){const gt=tt?To:ye.getTransfer(Z);z===i.FLOAT&&(ct=i.RGBA32F),z===i.HALF_FLOAT&&(ct=i.RGBA16F),z===i.UNSIGNED_BYTE&&(ct=gt===we?i.SRGB8_ALPHA8:i.RGBA8),z===i.UNSIGNED_SHORT_4_4_4_4&&(ct=i.RGBA4),z===i.UNSIGNED_SHORT_5_5_5_1&&(ct=i.RGB5_A1)}return(ct===i.R16F||ct===i.R32F||ct===i.RG16F||ct===i.RG32F||ct===i.RGBA16F||ct===i.RGBA32F)&&t.get("EXT_color_buffer_float"),ct}function y(w,S){let z;return w?S===null||S===ei||S===br?z=i.DEPTH24_STENCIL8:S===Xn?z=i.DEPTH32F_STENCIL8:S===Sr&&(z=i.DEPTH24_STENCIL8,le("DepthTexture: 16 bit depth attachment is not supported with stencil. Using 24-bit attachment.")):S===null||S===ei||S===br?z=i.DEPTH_COMPONENT24:S===Xn?z=i.DEPTH_COMPONENT32F:S===Sr&&(z=i.DEPTH_COMPONENT16),z}function T(w,S){return p(w)===!0||w.isFramebufferTexture&&w.minFilter!==on&&w.minFilter!==Ke?Math.log2(Math.max(S.width,S.height))+1:w.mipmaps!==void 0&&w.mipmaps.length>0?w.mipmaps.length:w.isCompressedTexture&&Array.isArray(w.image)?S.mipmaps.length:1}function A(w){const S=w.target;S.removeEventListener("dispose",A),v(S),S.isVideoTexture&&h.delete(S)}function C(w){const S=w.target;S.removeEventListener("dispose",C),F(S)}function v(w){const S=n.get(w);if(S.__webglInit===void 0)return;const z=w.source,Z=u.get(z);if(Z){const tt=Z[S.__cacheKey];tt.usedTimes--,tt.usedTimes===0&&b(w),Object.keys(Z).length===0&&u.delete(z)}n.remove(w)}function b(w){const S=n.get(w);i.deleteTexture(S.__webglTexture);const z=w.source,Z=u.get(z);delete Z[S.__cacheKey],o.memory.textures--}function F(w){const S=n.get(w);if(w.depthTexture&&(w.depthTexture.dispose(),n.remove(w.depthTexture)),w.isWebGLCubeRenderTarget)for(let Z=0;Z<6;Z++){if(Array.isArray(S.__webglFramebuffer[Z]))for(let tt=0;tt<S.__webglFramebuffer[Z].length;tt++)i.deleteFramebuffer(S.__webglFramebuffer[Z][tt]);else i.deleteFramebuffer(S.__webglFramebuffer[Z]);S.__webglDepthbuffer&&i.deleteRenderbuffer(S.__webglDepthbuffer[Z])}else{if(Array.isArray(S.__webglFramebuffer))for(let Z=0;Z<S.__webglFramebuffer.length;Z++)i.deleteFramebuffer(S.__webglFramebuffer[Z]);else i.deleteFramebuffer(S.__webglFramebuffer);if(S.__webglDepthbuffer&&i.deleteRenderbuffer(S.__webglDepthbuffer),S.__webglMultisampledFramebuffer&&i.deleteFramebuffer(S.__webglMultisampledFramebuffer),S.__webglColorRenderbuffer)for(let Z=0;Z<S.__webglColorRenderbuffer.length;Z++)S.__webglColorRenderbuffer[Z]&&i.deleteRenderbuffer(S.__webglColorRenderbuffer[Z]);S.__webglDepthRenderbuffer&&i.deleteRenderbuffer(S.__webglDepthRenderbuffer)}const z=w.textures;for(let Z=0,tt=z.length;Z<tt;Z++){const ct=n.get(z[Z]);ct.__webglTexture&&(i.deleteTexture(ct.__webglTexture),o.memory.textures--),n.remove(z[Z])}n.remove(w)}let P=0;function D(){P=0}function k(){const w=P;return w>=s.maxTextures&&le("WebGLTextures: Trying to use "+w+" texture units while this GPU supports only "+s.maxTextures),P+=1,w}function V(w){const S=[];return S.push(w.wrapS),S.push(w.wrapT),S.push(w.wrapR||0),S.push(w.magFilter),S.push(w.minFilter),S.push(w.anisotropy),S.push(w.internalFormat),S.push(w.format),S.push(w.type),S.push(w.generateMipmaps),S.push(w.premultiplyAlpha),S.push(w.flipY),S.push(w.unpackAlignment),S.push(w.colorSpace),S.join()}function N(w,S){const z=n.get(w);if(w.isVideoTexture&&L(w),w.isRenderTargetTexture===!1&&w.isExternalTexture!==!0&&w.version>0&&z.__version!==w.version){const Z=w.image;if(Z===null)le("WebGLRenderer: Texture marked for update but no image data found.");else if(Z.complete===!1)le("WebGLRenderer: Texture marked for update but image is incomplete");else{ot(z,w,S);return}}else w.isExternalTexture&&(z.__webglTexture=w.sourceTexture?w.sourceTexture:null);e.bindTexture(i.TEXTURE_2D,z.__webglTexture,i.TEXTURE0+S)}function I(w,S){const z=n.get(w);if(w.isRenderTargetTexture===!1&&w.version>0&&z.__version!==w.version){ot(z,w,S);return}else w.isExternalTexture&&(z.__webglTexture=w.sourceTexture?w.sourceTexture:null);e.bindTexture(i.TEXTURE_2D_ARRAY,z.__webglTexture,i.TEXTURE0+S)}function U(w,S){const z=n.get(w);if(w.isRenderTargetTexture===!1&&w.version>0&&z.__version!==w.version){ot(z,w,S);return}e.bindTexture(i.TEXTURE_3D,z.__webglTexture,i.TEXTURE0+S)}function W(w,S){const z=n.get(w);if(w.isCubeDepthTexture!==!0&&w.version>0&&z.__version!==w.version){pt(z,w,S);return}e.bindTexture(i.TEXTURE_CUBE_MAP,z.__webglTexture,i.TEXTURE0+S)}const K={[Ya]:i.REPEAT,[pi]:i.CLAMP_TO_EDGE,[ja]:i.MIRRORED_REPEAT},j={[on]:i.NEAREST,[bu]:i.NEAREST_MIPMAP_NEAREST,[Ur]:i.NEAREST_MIPMAP_LINEAR,[Ke]:i.LINEAR,[Ko]:i.LINEAR_MIPMAP_NEAREST,[Ii]:i.LINEAR_MIPMAP_LINEAR},ut={[Tu]:i.NEVER,[Du]:i.ALWAYS,[Au]:i.LESS,[Y0]:i.LEQUAL,[Cu]:i.EQUAL,[j0]:i.GEQUAL,[Ru]:i.GREATER,[Pu]:i.NOTEQUAL};function xt(w,S){if(S.type===Xn&&t.has("OES_texture_float_linear")===!1&&(S.magFilter===Ke||S.magFilter===Ko||S.magFilter===Ur||S.magFilter===Ii||S.minFilter===Ke||S.minFilter===Ko||S.minFilter===Ur||S.minFilter===Ii)&&le("WebGLRenderer: Unable to use linear filtering with floating point textures. OES_texture_float_linear not supported on this device."),i.texParameteri(w,i.TEXTURE_WRAP_S,K[S.wrapS]),i.texParameteri(w,i.TEXTURE_WRAP_T,K[S.wrapT]),(w===i.TEXTURE_3D||w===i.TEXTURE_2D_ARRAY)&&i.texParameteri(w,i.TEXTURE_WRAP_R,K[S.wrapR]),i.texParameteri(w,i.TEXTURE_MAG_FILTER,j[S.magFilter]),i.texParameteri(w,i.TEXTURE_MIN_FILTER,j[S.minFilter]),S.compareFunction&&(i.texParameteri(w,i.TEXTURE_COMPARE_MODE,i.COMPARE_REF_TO_TEXTURE),i.texParameteri(w,i.TEXTURE_COMPARE_FUNC,ut[S.compareFunction])),t.has("EXT_texture_filter_anisotropic")===!0){if(S.magFilter===on||S.minFilter!==Ur&&S.minFilter!==Ii||S.type===Xn&&t.has("OES_texture_float_linear")===!1)return;if(S.anisotropy>1||n.get(S).__currentAnisotropy){const z=t.get("EXT_texture_filter_anisotropic");i.texParameterf(w,z.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(S.anisotropy,s.getMaxAnisotropy())),n.get(S).__currentAnisotropy=S.anisotropy}}}function Ct(w,S){let z=!1;w.__webglInit===void 0&&(w.__webglInit=!0,S.addEventListener("dispose",A));const Z=S.source;let tt=u.get(Z);tt===void 0&&(tt={},u.set(Z,tt));const ct=V(S);if(ct!==w.__cacheKey){tt[ct]===void 0&&(tt[ct]={texture:i.createTexture(),usedTimes:0},o.memory.textures++,z=!0),tt[ct].usedTimes++;const gt=tt[w.__cacheKey];gt!==void 0&&(tt[w.__cacheKey].usedTimes--,gt.usedTimes===0&&b(S)),w.__cacheKey=ct,w.__webglTexture=tt[ct].texture}return z}function Lt(w,S,z){return Math.floor(Math.floor(w/z)/S)}function Yt(w,S,z,Z){const ct=w.updateRanges;if(ct.length===0)e.texSubImage2D(i.TEXTURE_2D,0,0,0,S.width,S.height,z,Z,S.data);else{ct.sort((St,ht)=>St.start-ht.start);let gt=0;for(let St=1;St<ct.length;St++){const ht=ct[gt],It=ct[St],kt=ht.start+ht.count,Ft=Lt(It.start,S.width,4),Xt=Lt(ht.start,S.width,4);It.start<=kt+1&&Ft===Xt&&Lt(It.start+It.count-1,S.width,4)===Ft?ht.count=Math.max(ht.count,It.start+It.count-ht.start):(++gt,ct[gt]=It)}ct.length=gt+1;const _t=i.getParameter(i.UNPACK_ROW_LENGTH),Dt=i.getParameter(i.UNPACK_SKIP_PIXELS),Bt=i.getParameter(i.UNPACK_SKIP_ROWS);i.pixelStorei(i.UNPACK_ROW_LENGTH,S.width);for(let St=0,ht=ct.length;St<ht;St++){const It=ct[St],kt=Math.floor(It.start/4),Ft=Math.ceil(It.count/4),Xt=kt%S.width,Y=Math.floor(kt/S.width),Pt=Ft,Et=1;i.pixelStorei(i.UNPACK_SKIP_PIXELS,Xt),i.pixelStorei(i.UNPACK_SKIP_ROWS,Y),e.texSubImage2D(i.TEXTURE_2D,0,Xt,Y,Pt,Et,z,Z,S.data)}w.clearUpdateRanges(),i.pixelStorei(i.UNPACK_ROW_LENGTH,_t),i.pixelStorei(i.UNPACK_SKIP_PIXELS,Dt),i.pixelStorei(i.UNPACK_SKIP_ROWS,Bt)}}function ot(w,S,z){let Z=i.TEXTURE_2D;(S.isDataArrayTexture||S.isCompressedArrayTexture)&&(Z=i.TEXTURE_2D_ARRAY),S.isData3DTexture&&(Z=i.TEXTURE_3D);const tt=Ct(w,S),ct=S.source;e.bindTexture(Z,w.__webglTexture,i.TEXTURE0+z);const gt=n.get(ct);if(ct.version!==gt.__version||tt===!0){e.activeTexture(i.TEXTURE0+z);const _t=ye.getPrimaries(ye.workingColorSpace),Dt=S.colorSpace===Di?null:ye.getPrimaries(S.colorSpace),Bt=S.colorSpace===Di||_t===Dt?i.NONE:i.BROWSER_DEFAULT_WEBGL;i.pixelStorei(i.UNPACK_FLIP_Y_WEBGL,S.flipY),i.pixelStorei(i.UNPACK_PREMULTIPLY_ALPHA_WEBGL,S.premultiplyAlpha),i.pixelStorei(i.UNPACK_ALIGNMENT,S.unpackAlignment),i.pixelStorei(i.UNPACK_COLORSPACE_CONVERSION_WEBGL,Bt);let St=x(S.image,!1,s.maxTextureSize);St=$(S,St);const ht=r.convert(S.format,S.colorSpace),It=r.convert(S.type);let kt=M(S.internalFormat,ht,It,S.colorSpace,S.isVideoTexture);xt(Z,S);let Ft;const Xt=S.mipmaps,Y=S.isVideoTexture!==!0,Pt=gt.__version===void 0||tt===!0,Et=ct.dataReady,Ot=T(S,St);if(S.isDepthTexture)kt=y(S.format===Ki,S.type),Pt&&(Y?e.texStorage2D(i.TEXTURE_2D,1,kt,St.width,St.height):e.texImage2D(i.TEXTURE_2D,0,kt,St.width,St.height,0,ht,It,null));else if(S.isDataTexture)if(Xt.length>0){Y&&Pt&&e.texStorage2D(i.TEXTURE_2D,Ot,kt,Xt[0].width,Xt[0].height);for(let bt=0,ft=Xt.length;bt<ft;bt++)Ft=Xt[bt],Y?Et&&e.texSubImage2D(i.TEXTURE_2D,bt,0,0,Ft.width,Ft.height,ht,It,Ft.data):e.texImage2D(i.TEXTURE_2D,bt,kt,Ft.width,Ft.height,0,ht,It,Ft.data);S.generateMipmaps=!1}else Y?(Pt&&e.texStorage2D(i.TEXTURE_2D,Ot,kt,St.width,St.height),Et&&Yt(S,St,ht,It)):e.texImage2D(i.TEXTURE_2D,0,kt,St.width,St.height,0,ht,It,St.data);else if(S.isCompressedTexture)if(S.isCompressedArrayTexture){Y&&Pt&&e.texStorage3D(i.TEXTURE_2D_ARRAY,Ot,kt,Xt[0].width,Xt[0].height,St.depth);for(let bt=0,ft=Xt.length;bt<ft;bt++)if(Ft=Xt[bt],S.format!==bn)if(ht!==null)if(Y){if(Et)if(S.layerUpdates.size>0){const zt=ec(Ft.width,Ft.height,S.format,S.type);for(const se of S.layerUpdates){const ue=Ft.data.subarray(se*zt/Ft.data.BYTES_PER_ELEMENT,(se+1)*zt/Ft.data.BYTES_PER_ELEMENT);e.compressedTexSubImage3D(i.TEXTURE_2D_ARRAY,bt,0,0,se,Ft.width,Ft.height,1,ht,ue)}S.clearLayerUpdates()}else e.compressedTexSubImage3D(i.TEXTURE_2D_ARRAY,bt,0,0,0,Ft.width,Ft.height,St.depth,ht,Ft.data)}else e.compressedTexImage3D(i.TEXTURE_2D_ARRAY,bt,kt,Ft.width,Ft.height,St.depth,0,Ft.data,0,0);else le("WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()");else Y?Et&&e.texSubImage3D(i.TEXTURE_2D_ARRAY,bt,0,0,0,Ft.width,Ft.height,St.depth,ht,It,Ft.data):e.texImage3D(i.TEXTURE_2D_ARRAY,bt,kt,Ft.width,Ft.height,St.depth,0,ht,It,Ft.data)}else{Y&&Pt&&e.texStorage2D(i.TEXTURE_2D,Ot,kt,Xt[0].width,Xt[0].height);for(let bt=0,ft=Xt.length;bt<ft;bt++)Ft=Xt[bt],S.format!==bn?ht!==null?Y?Et&&e.compressedTexSubImage2D(i.TEXTURE_2D,bt,0,0,Ft.width,Ft.height,ht,Ft.data):e.compressedTexImage2D(i.TEXTURE_2D,bt,kt,Ft.width,Ft.height,0,Ft.data):le("WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()"):Y?Et&&e.texSubImage2D(i.TEXTURE_2D,bt,0,0,Ft.width,Ft.height,ht,It,Ft.data):e.texImage2D(i.TEXTURE_2D,bt,kt,Ft.width,Ft.height,0,ht,It,Ft.data)}else if(S.isDataArrayTexture)if(Y){if(Pt&&e.texStorage3D(i.TEXTURE_2D_ARRAY,Ot,kt,St.width,St.height,St.depth),Et)if(S.layerUpdates.size>0){const bt=ec(St.width,St.height,S.format,S.type);for(const ft of S.layerUpdates){const zt=St.data.subarray(ft*bt/St.data.BYTES_PER_ELEMENT,(ft+1)*bt/St.data.BYTES_PER_ELEMENT);e.texSubImage3D(i.TEXTURE_2D_ARRAY,0,0,0,ft,St.width,St.height,1,ht,It,zt)}S.clearLayerUpdates()}else e.texSubImage3D(i.TEXTURE_2D_ARRAY,0,0,0,0,St.width,St.height,St.depth,ht,It,St.data)}else e.texImage3D(i.TEXTURE_2D_ARRAY,0,kt,St.width,St.height,St.depth,0,ht,It,St.data);else if(S.isData3DTexture)Y?(Pt&&e.texStorage3D(i.TEXTURE_3D,Ot,kt,St.width,St.height,St.depth),Et&&e.texSubImage3D(i.TEXTURE_3D,0,0,0,0,St.width,St.height,St.depth,ht,It,St.data)):e.texImage3D(i.TEXTURE_3D,0,kt,St.width,St.height,St.depth,0,ht,It,St.data);else if(S.isFramebufferTexture){if(Pt)if(Y)e.texStorage2D(i.TEXTURE_2D,Ot,kt,St.width,St.height);else{let bt=St.width,ft=St.height;for(let zt=0;zt<Ot;zt++)e.texImage2D(i.TEXTURE_2D,zt,kt,bt,ft,0,ht,It,null),bt>>=1,ft>>=1}}else if(Xt.length>0){if(Y&&Pt){const bt=B(Xt[0]);e.texStorage2D(i.TEXTURE_2D,Ot,kt,bt.width,bt.height)}for(let bt=0,ft=Xt.length;bt<ft;bt++)Ft=Xt[bt],Y?Et&&e.texSubImage2D(i.TEXTURE_2D,bt,0,0,ht,It,Ft):e.texImage2D(i.TEXTURE_2D,bt,kt,ht,It,Ft);S.generateMipmaps=!1}else if(Y){if(Pt){const bt=B(St);e.texStorage2D(i.TEXTURE_2D,Ot,kt,bt.width,bt.height)}Et&&e.texSubImage2D(i.TEXTURE_2D,0,0,0,ht,It,St)}else e.texImage2D(i.TEXTURE_2D,0,kt,ht,It,St);p(S)&&m(Z),gt.__version=ct.version,S.onUpdate&&S.onUpdate(S)}w.__version=S.version}function pt(w,S,z){if(S.image.length!==6)return;const Z=Ct(w,S),tt=S.source;e.bindTexture(i.TEXTURE_CUBE_MAP,w.__webglTexture,i.TEXTURE0+z);const ct=n.get(tt);if(tt.version!==ct.__version||Z===!0){e.activeTexture(i.TEXTURE0+z);const gt=ye.getPrimaries(ye.workingColorSpace),_t=S.colorSpace===Di?null:ye.getPrimaries(S.colorSpace),Dt=S.colorSpace===Di||gt===_t?i.NONE:i.BROWSER_DEFAULT_WEBGL;i.pixelStorei(i.UNPACK_FLIP_Y_WEBGL,S.flipY),i.pixelStorei(i.UNPACK_PREMULTIPLY_ALPHA_WEBGL,S.premultiplyAlpha),i.pixelStorei(i.UNPACK_ALIGNMENT,S.unpackAlignment),i.pixelStorei(i.UNPACK_COLORSPACE_CONVERSION_WEBGL,Dt);const Bt=S.isCompressedTexture||S.image[0].isCompressedTexture,St=S.image[0]&&S.image[0].isDataTexture,ht=[];for(let ft=0;ft<6;ft++)!Bt&&!St?ht[ft]=x(S.image[ft],!0,s.maxCubemapSize):ht[ft]=St?S.image[ft].image:S.image[ft],ht[ft]=$(S,ht[ft]);const It=ht[0],kt=r.convert(S.format,S.colorSpace),Ft=r.convert(S.type),Xt=M(S.internalFormat,kt,Ft,S.colorSpace),Y=S.isVideoTexture!==!0,Pt=ct.__version===void 0||Z===!0,Et=tt.dataReady;let Ot=T(S,It);xt(i.TEXTURE_CUBE_MAP,S);let bt;if(Bt){Y&&Pt&&e.texStorage2D(i.TEXTURE_CUBE_MAP,Ot,Xt,It.width,It.height);for(let ft=0;ft<6;ft++){bt=ht[ft].mipmaps;for(let zt=0;zt<bt.length;zt++){const se=bt[zt];S.format!==bn?kt!==null?Y?Et&&e.compressedTexSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+ft,zt,0,0,se.width,se.height,kt,se.data):e.compressedTexImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+ft,zt,Xt,se.width,se.height,0,se.data):le("WebGLRenderer: Attempt to load unsupported compressed texture format in .setTextureCube()"):Y?Et&&e.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+ft,zt,0,0,se.width,se.height,kt,Ft,se.data):e.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+ft,zt,Xt,se.width,se.height,0,kt,Ft,se.data)}}}else{if(bt=S.mipmaps,Y&&Pt){bt.length>0&&Ot++;const ft=B(ht[0]);e.texStorage2D(i.TEXTURE_CUBE_MAP,Ot,Xt,ft.width,ft.height)}for(let ft=0;ft<6;ft++)if(St){Y?Et&&e.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+ft,0,0,0,ht[ft].width,ht[ft].height,kt,Ft,ht[ft].data):e.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+ft,0,Xt,ht[ft].width,ht[ft].height,0,kt,Ft,ht[ft].data);for(let zt=0;zt<bt.length;zt++){const ue=bt[zt].image[ft].image;Y?Et&&e.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+ft,zt+1,0,0,ue.width,ue.height,kt,Ft,ue.data):e.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+ft,zt+1,Xt,ue.width,ue.height,0,kt,Ft,ue.data)}}else{Y?Et&&e.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+ft,0,0,0,kt,Ft,ht[ft]):e.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+ft,0,Xt,kt,Ft,ht[ft]);for(let zt=0;zt<bt.length;zt++){const se=bt[zt];Y?Et&&e.texSubImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+ft,zt+1,0,0,kt,Ft,se.image[ft]):e.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+ft,zt+1,Xt,kt,Ft,se.image[ft])}}}p(S)&&m(i.TEXTURE_CUBE_MAP),ct.__version=tt.version,S.onUpdate&&S.onUpdate(S)}w.__version=S.version}function vt(w,S,z,Z,tt,ct){const gt=r.convert(z.format,z.colorSpace),_t=r.convert(z.type),Dt=M(z.internalFormat,gt,_t,z.colorSpace),Bt=n.get(S),St=n.get(z);if(St.__renderTarget=S,!Bt.__hasExternalTextures){const ht=Math.max(1,S.width>>ct),It=Math.max(1,S.height>>ct);tt===i.TEXTURE_3D||tt===i.TEXTURE_2D_ARRAY?e.texImage3D(tt,ct,Dt,ht,It,S.depth,0,gt,_t,null):e.texImage2D(tt,ct,Dt,ht,It,0,gt,_t,null)}e.bindFramebuffer(i.FRAMEBUFFER,w),yt(S)?a.framebufferTexture2DMultisampleEXT(i.FRAMEBUFFER,Z,tt,St.__webglTexture,0,R(S)):(tt===i.TEXTURE_2D||tt>=i.TEXTURE_CUBE_MAP_POSITIVE_X&&tt<=i.TEXTURE_CUBE_MAP_NEGATIVE_Z)&&i.framebufferTexture2D(i.FRAMEBUFFER,Z,tt,St.__webglTexture,ct),e.bindFramebuffer(i.FRAMEBUFFER,null)}function Ut(w,S,z){if(i.bindRenderbuffer(i.RENDERBUFFER,w),S.depthBuffer){const Z=S.depthTexture,tt=Z&&Z.isDepthTexture?Z.type:null,ct=y(S.stencilBuffer,tt),gt=S.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT;yt(S)?a.renderbufferStorageMultisampleEXT(i.RENDERBUFFER,R(S),ct,S.width,S.height):z?i.renderbufferStorageMultisample(i.RENDERBUFFER,R(S),ct,S.width,S.height):i.renderbufferStorage(i.RENDERBUFFER,ct,S.width,S.height),i.framebufferRenderbuffer(i.FRAMEBUFFER,gt,i.RENDERBUFFER,w)}else{const Z=S.textures;for(let tt=0;tt<Z.length;tt++){const ct=Z[tt],gt=r.convert(ct.format,ct.colorSpace),_t=r.convert(ct.type),Dt=M(ct.internalFormat,gt,_t,ct.colorSpace);yt(S)?a.renderbufferStorageMultisampleEXT(i.RENDERBUFFER,R(S),Dt,S.width,S.height):z?i.renderbufferStorageMultisample(i.RENDERBUFFER,R(S),Dt,S.width,S.height):i.renderbufferStorage(i.RENDERBUFFER,Dt,S.width,S.height)}}i.bindRenderbuffer(i.RENDERBUFFER,null)}function q(w,S,z){const Z=S.isWebGLCubeRenderTarget===!0;if(e.bindFramebuffer(i.FRAMEBUFFER,w),!(S.depthTexture&&S.depthTexture.isDepthTexture))throw new Error("renderTarget.depthTexture must be an instance of THREE.DepthTexture");const tt=n.get(S.depthTexture);if(tt.__renderTarget=S,(!tt.__webglTexture||S.depthTexture.image.width!==S.width||S.depthTexture.image.height!==S.height)&&(S.depthTexture.image.width=S.width,S.depthTexture.image.height=S.height,S.depthTexture.needsUpdate=!0),Z){if(tt.__webglInit===void 0&&(tt.__webglInit=!0,S.depthTexture.addEventListener("dispose",A)),tt.__webglTexture===void 0){tt.__webglTexture=i.createTexture(),e.bindTexture(i.TEXTURE_CUBE_MAP,tt.__webglTexture),xt(i.TEXTURE_CUBE_MAP,S.depthTexture);const Bt=r.convert(S.depthTexture.format),St=r.convert(S.depthTexture.type);let ht;S.depthTexture.format===Mi?ht=i.DEPTH_COMPONENT24:S.depthTexture.format===Ki&&(ht=i.DEPTH24_STENCIL8);for(let It=0;It<6;It++)i.texImage2D(i.TEXTURE_CUBE_MAP_POSITIVE_X+It,0,ht,S.width,S.height,0,Bt,St,null)}}else N(S.depthTexture,0);const ct=tt.__webglTexture,gt=R(S),_t=Z?i.TEXTURE_CUBE_MAP_POSITIVE_X+z:i.TEXTURE_2D,Dt=S.depthTexture.format===Ki?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT;if(S.depthTexture.format===Mi)yt(S)?a.framebufferTexture2DMultisampleEXT(i.FRAMEBUFFER,Dt,_t,ct,0,gt):i.framebufferTexture2D(i.FRAMEBUFFER,Dt,_t,ct,0);else if(S.depthTexture.format===Ki)yt(S)?a.framebufferTexture2DMultisampleEXT(i.FRAMEBUFFER,Dt,_t,ct,0,gt):i.framebufferTexture2D(i.FRAMEBUFFER,Dt,_t,ct,0);else throw new Error("Unknown depthTexture format")}function H(w){const S=n.get(w),z=w.isWebGLCubeRenderTarget===!0;if(S.__boundDepthTexture!==w.depthTexture){const Z=w.depthTexture;if(S.__depthDisposeCallback&&S.__depthDisposeCallback(),Z){const tt=()=>{delete S.__boundDepthTexture,delete S.__depthDisposeCallback,Z.removeEventListener("dispose",tt)};Z.addEventListener("dispose",tt),S.__depthDisposeCallback=tt}S.__boundDepthTexture=Z}if(w.depthTexture&&!S.__autoAllocateDepthBuffer)if(z)for(let Z=0;Z<6;Z++)q(S.__webglFramebuffer[Z],w,Z);else{const Z=w.texture.mipmaps;Z&&Z.length>0?q(S.__webglFramebuffer[0],w,0):q(S.__webglFramebuffer,w,0)}else if(z){S.__webglDepthbuffer=[];for(let Z=0;Z<6;Z++)if(e.bindFramebuffer(i.FRAMEBUFFER,S.__webglFramebuffer[Z]),S.__webglDepthbuffer[Z]===void 0)S.__webglDepthbuffer[Z]=i.createRenderbuffer(),Ut(S.__webglDepthbuffer[Z],w,!1);else{const tt=w.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,ct=S.__webglDepthbuffer[Z];i.bindRenderbuffer(i.RENDERBUFFER,ct),i.framebufferRenderbuffer(i.FRAMEBUFFER,tt,i.RENDERBUFFER,ct)}}else{const Z=w.texture.mipmaps;if(Z&&Z.length>0?e.bindFramebuffer(i.FRAMEBUFFER,S.__webglFramebuffer[0]):e.bindFramebuffer(i.FRAMEBUFFER,S.__webglFramebuffer),S.__webglDepthbuffer===void 0)S.__webglDepthbuffer=i.createRenderbuffer(),Ut(S.__webglDepthbuffer,w,!1);else{const tt=w.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,ct=S.__webglDepthbuffer;i.bindRenderbuffer(i.RENDERBUFFER,ct),i.framebufferRenderbuffer(i.FRAMEBUFFER,tt,i.RENDERBUFFER,ct)}}e.bindFramebuffer(i.FRAMEBUFFER,null)}function mt(w,S,z){const Z=n.get(w);S!==void 0&&vt(Z.__webglFramebuffer,w,w.texture,i.COLOR_ATTACHMENT0,i.TEXTURE_2D,0),z!==void 0&&H(w)}function dt(w){const S=w.texture,z=n.get(w),Z=n.get(S);w.addEventListener("dispose",C);const tt=w.textures,ct=w.isWebGLCubeRenderTarget===!0,gt=tt.length>1;if(gt||(Z.__webglTexture===void 0&&(Z.__webglTexture=i.createTexture()),Z.__version=S.version,o.memory.textures++),ct){z.__webglFramebuffer=[];for(let _t=0;_t<6;_t++)if(S.mipmaps&&S.mipmaps.length>0){z.__webglFramebuffer[_t]=[];for(let Dt=0;Dt<S.mipmaps.length;Dt++)z.__webglFramebuffer[_t][Dt]=i.createFramebuffer()}else z.__webglFramebuffer[_t]=i.createFramebuffer()}else{if(S.mipmaps&&S.mipmaps.length>0){z.__webglFramebuffer=[];for(let _t=0;_t<S.mipmaps.length;_t++)z.__webglFramebuffer[_t]=i.createFramebuffer()}else z.__webglFramebuffer=i.createFramebuffer();if(gt)for(let _t=0,Dt=tt.length;_t<Dt;_t++){const Bt=n.get(tt[_t]);Bt.__webglTexture===void 0&&(Bt.__webglTexture=i.createTexture(),o.memory.textures++)}if(w.samples>0&&yt(w)===!1){z.__webglMultisampledFramebuffer=i.createFramebuffer(),z.__webglColorRenderbuffer=[],e.bindFramebuffer(i.FRAMEBUFFER,z.__webglMultisampledFramebuffer);for(let _t=0;_t<tt.length;_t++){const Dt=tt[_t];z.__webglColorRenderbuffer[_t]=i.createRenderbuffer(),i.bindRenderbuffer(i.RENDERBUFFER,z.__webglColorRenderbuffer[_t]);const Bt=r.convert(Dt.format,Dt.colorSpace),St=r.convert(Dt.type),ht=M(Dt.internalFormat,Bt,St,Dt.colorSpace,w.isXRRenderTarget===!0),It=R(w);i.renderbufferStorageMultisample(i.RENDERBUFFER,It,ht,w.width,w.height),i.framebufferRenderbuffer(i.FRAMEBUFFER,i.COLOR_ATTACHMENT0+_t,i.RENDERBUFFER,z.__webglColorRenderbuffer[_t])}i.bindRenderbuffer(i.RENDERBUFFER,null),w.depthBuffer&&(z.__webglDepthRenderbuffer=i.createRenderbuffer(),Ut(z.__webglDepthRenderbuffer,w,!0)),e.bindFramebuffer(i.FRAMEBUFFER,null)}}if(ct){e.bindTexture(i.TEXTURE_CUBE_MAP,Z.__webglTexture),xt(i.TEXTURE_CUBE_MAP,S);for(let _t=0;_t<6;_t++)if(S.mipmaps&&S.mipmaps.length>0)for(let Dt=0;Dt<S.mipmaps.length;Dt++)vt(z.__webglFramebuffer[_t][Dt],w,S,i.COLOR_ATTACHMENT0,i.TEXTURE_CUBE_MAP_POSITIVE_X+_t,Dt);else vt(z.__webglFramebuffer[_t],w,S,i.COLOR_ATTACHMENT0,i.TEXTURE_CUBE_MAP_POSITIVE_X+_t,0);p(S)&&m(i.TEXTURE_CUBE_MAP),e.unbindTexture()}else if(gt){for(let _t=0,Dt=tt.length;_t<Dt;_t++){const Bt=tt[_t],St=n.get(Bt);let ht=i.TEXTURE_2D;(w.isWebGL3DRenderTarget||w.isWebGLArrayRenderTarget)&&(ht=w.isWebGL3DRenderTarget?i.TEXTURE_3D:i.TEXTURE_2D_ARRAY),e.bindTexture(ht,St.__webglTexture),xt(ht,Bt),vt(z.__webglFramebuffer,w,Bt,i.COLOR_ATTACHMENT0+_t,ht,0),p(Bt)&&m(ht)}e.unbindTexture()}else{let _t=i.TEXTURE_2D;if((w.isWebGL3DRenderTarget||w.isWebGLArrayRenderTarget)&&(_t=w.isWebGL3DRenderTarget?i.TEXTURE_3D:i.TEXTURE_2D_ARRAY),e.bindTexture(_t,Z.__webglTexture),xt(_t,S),S.mipmaps&&S.mipmaps.length>0)for(let Dt=0;Dt<S.mipmaps.length;Dt++)vt(z.__webglFramebuffer[Dt],w,S,i.COLOR_ATTACHMENT0,_t,Dt);else vt(z.__webglFramebuffer,w,S,i.COLOR_ATTACHMENT0,_t,0);p(S)&&m(_t),e.unbindTexture()}w.depthBuffer&&H(w)}function J(w){const S=w.textures;for(let z=0,Z=S.length;z<Z;z++){const tt=S[z];if(p(tt)){const ct=_(w),gt=n.get(tt).__webglTexture;e.bindTexture(ct,gt),m(ct),e.unbindTexture()}}}const at=[],Q=[];function lt(w){if(w.samples>0){if(yt(w)===!1){const S=w.textures,z=w.width,Z=w.height;let tt=i.COLOR_BUFFER_BIT;const ct=w.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT,gt=n.get(w),_t=S.length>1;if(_t)for(let Bt=0;Bt<S.length;Bt++)e.bindFramebuffer(i.FRAMEBUFFER,gt.__webglMultisampledFramebuffer),i.framebufferRenderbuffer(i.FRAMEBUFFER,i.COLOR_ATTACHMENT0+Bt,i.RENDERBUFFER,null),e.bindFramebuffer(i.FRAMEBUFFER,gt.__webglFramebuffer),i.framebufferTexture2D(i.DRAW_FRAMEBUFFER,i.COLOR_ATTACHMENT0+Bt,i.TEXTURE_2D,null,0);e.bindFramebuffer(i.READ_FRAMEBUFFER,gt.__webglMultisampledFramebuffer);const Dt=w.texture.mipmaps;Dt&&Dt.length>0?e.bindFramebuffer(i.DRAW_FRAMEBUFFER,gt.__webglFramebuffer[0]):e.bindFramebuffer(i.DRAW_FRAMEBUFFER,gt.__webglFramebuffer);for(let Bt=0;Bt<S.length;Bt++){if(w.resolveDepthBuffer&&(w.depthBuffer&&(tt|=i.DEPTH_BUFFER_BIT),w.stencilBuffer&&w.resolveStencilBuffer&&(tt|=i.STENCIL_BUFFER_BIT)),_t){i.framebufferRenderbuffer(i.READ_FRAMEBUFFER,i.COLOR_ATTACHMENT0,i.RENDERBUFFER,gt.__webglColorRenderbuffer[Bt]);const St=n.get(S[Bt]).__webglTexture;i.framebufferTexture2D(i.DRAW_FRAMEBUFFER,i.COLOR_ATTACHMENT0,i.TEXTURE_2D,St,0)}i.blitFramebuffer(0,0,z,Z,0,0,z,Z,tt,i.NEAREST),l===!0&&(at.length=0,Q.length=0,at.push(i.COLOR_ATTACHMENT0+Bt),w.depthBuffer&&w.resolveDepthBuffer===!1&&(at.push(ct),Q.push(ct),i.invalidateFramebuffer(i.DRAW_FRAMEBUFFER,Q)),i.invalidateFramebuffer(i.READ_FRAMEBUFFER,at))}if(e.bindFramebuffer(i.READ_FRAMEBUFFER,null),e.bindFramebuffer(i.DRAW_FRAMEBUFFER,null),_t)for(let Bt=0;Bt<S.length;Bt++){e.bindFramebuffer(i.FRAMEBUFFER,gt.__webglMultisampledFramebuffer),i.framebufferRenderbuffer(i.FRAMEBUFFER,i.COLOR_ATTACHMENT0+Bt,i.RENDERBUFFER,gt.__webglColorRenderbuffer[Bt]);const St=n.get(S[Bt]).__webglTexture;e.bindFramebuffer(i.FRAMEBUFFER,gt.__webglFramebuffer),i.framebufferTexture2D(i.DRAW_FRAMEBUFFER,i.COLOR_ATTACHMENT0+Bt,i.TEXTURE_2D,St,0)}e.bindFramebuffer(i.DRAW_FRAMEBUFFER,gt.__webglMultisampledFramebuffer)}else if(w.depthBuffer&&w.resolveDepthBuffer===!1&&l){const S=w.stencilBuffer?i.DEPTH_STENCIL_ATTACHMENT:i.DEPTH_ATTACHMENT;i.invalidateFramebuffer(i.DRAW_FRAMEBUFFER,[S])}}}function R(w){return Math.min(s.maxSamples,w.samples)}function yt(w){const S=n.get(w);return w.samples>0&&t.has("WEBGL_multisampled_render_to_texture")===!0&&S.__useRenderToTexture!==!1}function L(w){const S=o.render.frame;h.get(w)!==S&&(h.set(w,S),w.update())}function $(w,S){const z=w.colorSpace,Z=w.format,tt=w.type;return w.isCompressedTexture===!0||w.isVideoTexture===!0||z!==zs&&z!==Di&&(ye.getTransfer(z)===we?(Z!==bn||tt!==Dn)&&le("WebGLTextures: sRGB encoded textures have to use RGBAFormat and UnsignedByteType."):Me("WebGLTextures: Unsupported texture color space:",z)),S}function B(w){return typeof HTMLImageElement<"u"&&w instanceof HTMLImageElement?(c.width=w.naturalWidth||w.width,c.height=w.naturalHeight||w.height):typeof VideoFrame<"u"&&w instanceof VideoFrame?(c.width=w.displayWidth,c.height=w.displayHeight):(c.width=w.width,c.height=w.height),c}this.allocateTextureUnit=k,this.resetTextureUnits=D,this.setTexture2D=N,this.setTexture2DArray=I,this.setTexture3D=U,this.setTextureCube=W,this.rebindTextures=mt,this.setupRenderTarget=dt,this.updateRenderTargetMipmap=J,this.updateMultisampleRenderTarget=lt,this.setupDepthRenderbuffer=H,this.setupFrameBufferTexture=vt,this.useMultisampledRTT=yt,this.isReversedDepthBuffer=function(){return e.buffers.depth.getReversed()}}function t3(i,t){function e(n,s=Di){let r;const o=ye.getTransfer(s);if(n===Dn)return i.UNSIGNED_BYTE;if(n===G0)return i.UNSIGNED_SHORT_4_4_4_4;if(n===H0)return i.UNSIGNED_SHORT_5_5_5_1;if(n===rh)return i.UNSIGNED_INT_5_9_9_9_REV;if(n===oh)return i.UNSIGNED_INT_10F_11F_11F_REV;if(n===ih)return i.BYTE;if(n===sh)return i.SHORT;if(n===Sr)return i.UNSIGNED_SHORT;if(n===V0)return i.INT;if(n===ei)return i.UNSIGNED_INT;if(n===Xn)return i.FLOAT;if(n===vi)return i.HALF_FLOAT;if(n===ah)return i.ALPHA;if(n===lh)return i.RGB;if(n===bn)return i.RGBA;if(n===Mi)return i.DEPTH_COMPONENT;if(n===Ki)return i.DEPTH_STENCIL;if(n===ko)return i.RED;if(n===W0)return i.RED_INTEGER;if(n===Os)return i.RG;if(n===X0)return i.RG_INTEGER;if(n===q0)return i.RGBA_INTEGER;if(n===go||n===xo||n===_o||n===vo)if(o===we)if(r=t.get("WEBGL_compressed_texture_s3tc_srgb"),r!==null){if(n===go)return r.COMPRESSED_SRGB_S3TC_DXT1_EXT;if(n===xo)return r.COMPRESSED_SRGB_ALPHA_S3TC_DXT1_EXT;if(n===_o)return r.COMPRESSED_SRGB_ALPHA_S3TC_DXT3_EXT;if(n===vo)return r.COMPRESSED_SRGB_ALPHA_S3TC_DXT5_EXT}else return null;else if(r=t.get("WEBGL_compressed_texture_s3tc"),r!==null){if(n===go)return r.COMPRESSED_RGB_S3TC_DXT1_EXT;if(n===xo)return r.COMPRESSED_RGBA_S3TC_DXT1_EXT;if(n===_o)return r.COMPRESSED_RGBA_S3TC_DXT3_EXT;if(n===vo)return r.COMPRESSED_RGBA_S3TC_DXT5_EXT}else return null;if(n===Za||n===Ka||n===Ja||n===$a)if(r=t.get("WEBGL_compressed_texture_pvrtc"),r!==null){if(n===Za)return r.COMPRESSED_RGB_PVRTC_4BPPV1_IMG;if(n===Ka)return r.COMPRESSED_RGB_PVRTC_2BPPV1_IMG;if(n===Ja)return r.COMPRESSED_RGBA_PVRTC_4BPPV1_IMG;if(n===$a)return r.COMPRESSED_RGBA_PVRTC_2BPPV1_IMG}else return null;if(n===Qa||n===t0||n===e0||n===n0||n===i0||n===s0||n===r0)if(r=t.get("WEBGL_compressed_texture_etc"),r!==null){if(n===Qa||n===t0)return o===we?r.COMPRESSED_SRGB8_ETC2:r.COMPRESSED_RGB8_ETC2;if(n===e0)return o===we?r.COMPRESSED_SRGB8_ALPHA8_ETC2_EAC:r.COMPRESSED_RGBA8_ETC2_EAC;if(n===n0)return r.COMPRESSED_R11_EAC;if(n===i0)return r.COMPRESSED_SIGNED_R11_EAC;if(n===s0)return r.COMPRESSED_RG11_EAC;if(n===r0)return r.COMPRESSED_SIGNED_RG11_EAC}else return null;if(n===o0||n===a0||n===l0||n===c0||n===h0||n===u0||n===f0||n===d0||n===p0||n===m0||n===g0||n===x0||n===_0||n===v0)if(r=t.get("WEBGL_compressed_texture_astc"),r!==null){if(n===o0)return o===we?r.COMPRESSED_SRGB8_ALPHA8_ASTC_4x4_KHR:r.COMPRESSED_RGBA_ASTC_4x4_KHR;if(n===a0)return o===we?r.COMPRESSED_SRGB8_ALPHA8_ASTC_5x4_KHR:r.COMPRESSED_RGBA_ASTC_5x4_KHR;if(n===l0)return o===we?r.COMPRESSED_SRGB8_ALPHA8_ASTC_5x5_KHR:r.COMPRESSED_RGBA_ASTC_5x5_KHR;if(n===c0)return o===we?r.COMPRESSED_SRGB8_ALPHA8_ASTC_6x5_KHR:r.COMPRESSED_RGBA_ASTC_6x5_KHR;if(n===h0)return o===we?r.COMPRESSED_SRGB8_ALPHA8_ASTC_6x6_KHR:r.COMPRESSED_RGBA_ASTC_6x6_KHR;if(n===u0)return o===we?r.COMPRESSED_SRGB8_ALPHA8_ASTC_8x5_KHR:r.COMPRESSED_RGBA_ASTC_8x5_KHR;if(n===f0)return o===we?r.COMPRESSED_SRGB8_ALPHA8_ASTC_8x6_KHR:r.COMPRESSED_RGBA_ASTC_8x6_KHR;if(n===d0)return o===we?r.COMPRESSED_SRGB8_ALPHA8_ASTC_8x8_KHR:r.COMPRESSED_RGBA_ASTC_8x8_KHR;if(n===p0)return o===we?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x5_KHR:r.COMPRESSED_RGBA_ASTC_10x5_KHR;if(n===m0)return o===we?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x6_KHR:r.COMPRESSED_RGBA_ASTC_10x6_KHR;if(n===g0)return o===we?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x8_KHR:r.COMPRESSED_RGBA_ASTC_10x8_KHR;if(n===x0)return o===we?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x10_KHR:r.COMPRESSED_RGBA_ASTC_10x10_KHR;if(n===_0)return o===we?r.COMPRESSED_SRGB8_ALPHA8_ASTC_12x10_KHR:r.COMPRESSED_RGBA_ASTC_12x10_KHR;if(n===v0)return o===we?r.COMPRESSED_SRGB8_ALPHA8_ASTC_12x12_KHR:r.COMPRESSED_RGBA_ASTC_12x12_KHR}else return null;if(n===M0||n===y0||n===S0)if(r=t.get("EXT_texture_compression_bptc"),r!==null){if(n===M0)return o===we?r.COMPRESSED_SRGB_ALPHA_BPTC_UNORM_EXT:r.COMPRESSED_RGBA_BPTC_UNORM_EXT;if(n===y0)return r.COMPRESSED_RGB_BPTC_SIGNED_FLOAT_EXT;if(n===S0)return r.COMPRESSED_RGB_BPTC_UNSIGNED_FLOAT_EXT}else return null;if(n===b0||n===w0||n===E0||n===T0)if(r=t.get("EXT_texture_compression_rgtc"),r!==null){if(n===b0)return r.COMPRESSED_RED_RGTC1_EXT;if(n===w0)return r.COMPRESSED_SIGNED_RED_RGTC1_EXT;if(n===E0)return r.COMPRESSED_RED_GREEN_RGTC2_EXT;if(n===T0)return r.COMPRESSED_SIGNED_RED_GREEN_RGTC2_EXT}else return null;return n===br?i.UNSIGNED_INT_24_8:i[n]!==void 0?i[n]:null}return{convert:e}}const e3=`
void main() {

	gl_Position = vec4( position, 1.0 );

}`,n3=`
uniform sampler2DArray depthColor;
uniform float depthWidth;
uniform float depthHeight;

void main() {

	vec2 coord = vec2( gl_FragCoord.x / depthWidth, gl_FragCoord.y / depthHeight );

	if ( coord.x >= 1.0 ) {

		gl_FragDepth = texture( depthColor, vec3( coord.x - 1.0, coord.y, 1 ) ).r;

	} else {

		gl_FragDepth = texture( depthColor, vec3( coord.x, coord.y, 0 ) ).r;

	}

}`;class i3{constructor(){this.texture=null,this.mesh=null,this.depthNear=0,this.depthFar=0}init(t,e){if(this.texture===null){const n=new vh(t.texture);(t.depthNear!==e.depthNear||t.depthFar!==e.depthFar)&&(this.depthNear=t.depthNear,this.depthFar=t.depthFar),this.texture=n}}getMesh(t){if(this.texture!==null&&this.mesh===null){const e=t.cameras[0].viewport,n=new fn({vertexShader:e3,fragmentShader:n3,uniforms:{depthColor:{value:this.texture},depthWidth:{value:e.z},depthHeight:{value:e.w}}});this.mesh=new xe(new Un(20,20),n)}return this.mesh}reset(){this.texture=null,this.mesh=null}getDepthTexture(){return this.texture}}class s3 extends es{constructor(t,e){super();const n=this;let s=null,r=1,o=null,a="local-floor",l=1,c=null,h=null,f=null,u=null,d=null,g=null;const x=typeof XRWebGLBinding<"u",p=new i3,m={},_=e.getContextAttributes();let M=null,y=null;const T=[],A=[],C=new Tt;let v=null;const b=new Rn;b.viewport=new Be;const F=new Rn;F.viewport=new Be;const P=[b,F],D=new m1;let k=null,V=null;this.cameraAutoUpdate=!0,this.enabled=!1,this.isPresenting=!1,this.getController=function(ot){let pt=T[ot];return pt===void 0&&(pt=new na,T[ot]=pt),pt.getTargetRaySpace()},this.getControllerGrip=function(ot){let pt=T[ot];return pt===void 0&&(pt=new na,T[ot]=pt),pt.getGripSpace()},this.getHand=function(ot){let pt=T[ot];return pt===void 0&&(pt=new na,T[ot]=pt),pt.getHandSpace()};function N(ot){const pt=A.indexOf(ot.inputSource);if(pt===-1)return;const vt=T[pt];vt!==void 0&&(vt.update(ot.inputSource,ot.frame,c||o),vt.dispatchEvent({type:ot.type,data:ot.inputSource}))}function I(){s.removeEventListener("select",N),s.removeEventListener("selectstart",N),s.removeEventListener("selectend",N),s.removeEventListener("squeeze",N),s.removeEventListener("squeezestart",N),s.removeEventListener("squeezeend",N),s.removeEventListener("end",I),s.removeEventListener("inputsourceschange",U);for(let ot=0;ot<T.length;ot++){const pt=A[ot];pt!==null&&(A[ot]=null,T[ot].disconnect(pt))}k=null,V=null,p.reset();for(const ot in m)delete m[ot];t.setRenderTarget(M),d=null,u=null,f=null,s=null,y=null,Yt.stop(),n.isPresenting=!1,t.setPixelRatio(v),t.setSize(C.width,C.height,!1),n.dispatchEvent({type:"sessionend"})}this.setFramebufferScaleFactor=function(ot){r=ot,n.isPresenting===!0&&le("WebXRManager: Cannot change framebuffer scale while presenting.")},this.setReferenceSpaceType=function(ot){a=ot,n.isPresenting===!0&&le("WebXRManager: Cannot change reference space type while presenting.")},this.getReferenceSpace=function(){return c||o},this.setReferenceSpace=function(ot){c=ot},this.getBaseLayer=function(){return u!==null?u:d},this.getBinding=function(){return f===null&&x&&(f=new XRWebGLBinding(s,e)),f},this.getFrame=function(){return g},this.getSession=function(){return s},this.setSession=async function(ot){if(s=ot,s!==null){if(M=t.getRenderTarget(),s.addEventListener("select",N),s.addEventListener("selectstart",N),s.addEventListener("selectend",N),s.addEventListener("squeeze",N),s.addEventListener("squeezestart",N),s.addEventListener("squeezeend",N),s.addEventListener("end",I),s.addEventListener("inputsourceschange",U),_.xrCompatible!==!0&&await e.makeXRCompatible(),v=t.getPixelRatio(),t.getSize(C),x&&"createProjectionLayer"in XRWebGLBinding.prototype){let vt=null,Ut=null,q=null;_.depth&&(q=_.stencil?e.DEPTH24_STENCIL8:e.DEPTH_COMPONENT24,vt=_.stencil?Ki:Mi,Ut=_.stencil?br:ei);const H={colorFormat:e.RGBA8,depthFormat:q,scaleFactor:r};f=this.getBinding(),u=f.createProjectionLayer(H),s.updateRenderState({layers:[u]}),t.setPixelRatio(1),t.setSize(u.textureWidth,u.textureHeight,!1),y=new ti(u.textureWidth,u.textureHeight,{format:bn,type:Dn,depthTexture:new Tr(u.textureWidth,u.textureHeight,Ut,void 0,void 0,void 0,void 0,void 0,void 0,vt),stencilBuffer:_.stencil,colorSpace:t.outputColorSpace,samples:_.antialias?4:0,resolveDepthBuffer:u.ignoreDepthValues===!1,resolveStencilBuffer:u.ignoreDepthValues===!1})}else{const vt={antialias:_.antialias,alpha:!0,depth:_.depth,stencil:_.stencil,framebufferScaleFactor:r};d=new XRWebGLLayer(s,e,vt),s.updateRenderState({baseLayer:d}),t.setPixelRatio(1),t.setSize(d.framebufferWidth,d.framebufferHeight,!1),y=new ti(d.framebufferWidth,d.framebufferHeight,{format:bn,type:Dn,colorSpace:t.outputColorSpace,stencilBuffer:_.stencil,resolveDepthBuffer:d.ignoreDepthValues===!1,resolveStencilBuffer:d.ignoreDepthValues===!1})}y.isXRRenderTarget=!0,this.setFoveation(l),c=null,o=await s.requestReferenceSpace(a),Yt.setContext(s),Yt.start(),n.isPresenting=!0,n.dispatchEvent({type:"sessionstart"})}},this.getEnvironmentBlendMode=function(){if(s!==null)return s.environmentBlendMode},this.getDepthTexture=function(){return p.getDepthTexture()};function U(ot){for(let pt=0;pt<ot.removed.length;pt++){const vt=ot.removed[pt],Ut=A.indexOf(vt);Ut>=0&&(A[Ut]=null,T[Ut].disconnect(vt))}for(let pt=0;pt<ot.added.length;pt++){const vt=ot.added[pt];let Ut=A.indexOf(vt);if(Ut===-1){for(let H=0;H<T.length;H++)if(H>=A.length){A.push(vt),Ut=H;break}else if(A[H]===null){A[H]=vt,Ut=H;break}if(Ut===-1)break}const q=T[Ut];q&&q.connect(vt)}}const W=new O,K=new O;function j(ot,pt,vt){W.setFromMatrixPosition(pt.matrixWorld),K.setFromMatrixPosition(vt.matrixWorld);const Ut=W.distanceTo(K),q=pt.projectionMatrix.elements,H=vt.projectionMatrix.elements,mt=q[14]/(q[10]-1),dt=q[14]/(q[10]+1),J=(q[9]+1)/q[5],at=(q[9]-1)/q[5],Q=(q[8]-1)/q[0],lt=(H[8]+1)/H[0],R=mt*Q,yt=mt*lt,L=Ut/(-Q+lt),$=L*-Q;if(pt.matrixWorld.decompose(ot.position,ot.quaternion,ot.scale),ot.translateX($),ot.translateZ(L),ot.matrixWorld.compose(ot.position,ot.quaternion,ot.scale),ot.matrixWorldInverse.copy(ot.matrixWorld).invert(),q[10]===-1)ot.projectionMatrix.copy(pt.projectionMatrix),ot.projectionMatrixInverse.copy(pt.projectionMatrixInverse);else{const B=mt+L,w=dt+L,S=R-$,z=yt+(Ut-$),Z=J*dt/w*B,tt=at*dt/w*B;ot.projectionMatrix.makePerspective(S,z,Z,tt,B,w),ot.projectionMatrixInverse.copy(ot.projectionMatrix).invert()}}function ut(ot,pt){pt===null?ot.matrixWorld.copy(ot.matrix):ot.matrixWorld.multiplyMatrices(pt.matrixWorld,ot.matrix),ot.matrixWorldInverse.copy(ot.matrixWorld).invert()}this.updateCamera=function(ot){if(s===null)return;let pt=ot.near,vt=ot.far;p.texture!==null&&(p.depthNear>0&&(pt=p.depthNear),p.depthFar>0&&(vt=p.depthFar)),D.near=F.near=b.near=pt,D.far=F.far=b.far=vt,(k!==D.near||V!==D.far)&&(s.updateRenderState({depthNear:D.near,depthFar:D.far}),k=D.near,V=D.far),D.layers.mask=ot.layers.mask|6,b.layers.mask=D.layers.mask&-5,F.layers.mask=D.layers.mask&-3;const Ut=ot.parent,q=D.cameras;ut(D,Ut);for(let H=0;H<q.length;H++)ut(q[H],Ut);q.length===2?j(D,b,F):D.projectionMatrix.copy(b.projectionMatrix),xt(ot,D,Ut)};function xt(ot,pt,vt){vt===null?ot.matrix.copy(pt.matrixWorld):(ot.matrix.copy(vt.matrixWorld),ot.matrix.invert(),ot.matrix.multiply(pt.matrixWorld)),ot.matrix.decompose(ot.position,ot.quaternion,ot.scale),ot.updateMatrixWorld(!0),ot.projectionMatrix.copy(pt.projectionMatrix),ot.projectionMatrixInverse.copy(pt.projectionMatrixInverse),ot.isPerspectiveCamera&&(ot.fov=Er*2*Math.atan(1/ot.projectionMatrix.elements[5]),ot.zoom=1)}this.getCamera=function(){return D},this.getFoveation=function(){if(!(u===null&&d===null))return l},this.setFoveation=function(ot){l=ot,u!==null&&(u.fixedFoveation=ot),d!==null&&d.fixedFoveation!==void 0&&(d.fixedFoveation=ot)},this.hasDepthSensing=function(){return p.texture!==null},this.getDepthSensingMesh=function(){return p.getMesh(D)},this.getCameraTexture=function(ot){return m[ot]};let Ct=null;function Lt(ot,pt){if(h=pt.getViewerPose(c||o),g=pt,h!==null){const vt=h.views;d!==null&&(t.setRenderTargetFramebuffer(y,d.framebuffer),t.setRenderTarget(y));let Ut=!1;vt.length!==D.cameras.length&&(D.cameras.length=0,Ut=!0);for(let dt=0;dt<vt.length;dt++){const J=vt[dt];let at=null;if(d!==null)at=d.getViewport(J);else{const lt=f.getViewSubImage(u,J);at=lt.viewport,dt===0&&(t.setRenderTargetTextures(y,lt.colorTexture,lt.depthStencilTexture),t.setRenderTarget(y))}let Q=P[dt];Q===void 0&&(Q=new Rn,Q.layers.enable(dt),Q.viewport=new Be,P[dt]=Q),Q.matrix.fromArray(J.transform.matrix),Q.matrix.decompose(Q.position,Q.quaternion,Q.scale),Q.projectionMatrix.fromArray(J.projectionMatrix),Q.projectionMatrixInverse.copy(Q.projectionMatrix).invert(),Q.viewport.set(at.x,at.y,at.width,at.height),dt===0&&(D.matrix.copy(Q.matrix),D.matrix.decompose(D.position,D.quaternion,D.scale)),Ut===!0&&D.cameras.push(Q)}const q=s.enabledFeatures;if(q&&q.includes("depth-sensing")&&s.depthUsage=="gpu-optimized"&&x){f=n.getBinding();const dt=f.getDepthInformation(vt[0]);dt&&dt.isValid&&dt.texture&&p.init(dt,s.renderState)}if(q&&q.includes("camera-access")&&x){t.state.unbindTexture(),f=n.getBinding();for(let dt=0;dt<vt.length;dt++){const J=vt[dt].camera;if(J){let at=m[J];at||(at=new vh,m[J]=at);const Q=f.getCameraImage(J);at.sourceTexture=Q}}}}for(let vt=0;vt<T.length;vt++){const Ut=A[vt],q=T[vt];Ut!==null&&q!==void 0&&q.update(Ut,pt,c||o)}Ct&&Ct(ot,pt),pt.detectedPlanes&&n.dispatchEvent({type:"planesdetected",data:pt}),g=null}const Yt=new Ih;Yt.setAnimationLoop(Lt),this.setAnimationLoop=function(ot){Ct=ot},this.dispose=function(){}}}const Xi=new ni,r3=new Ee;function o3(i,t){function e(p,m){p.matrixAutoUpdate===!0&&p.updateMatrix(),m.value.copy(p.matrix)}function n(p,m){m.color.getRGB(p.fogColor.value,Ph(i)),m.isFog?(p.fogNear.value=m.near,p.fogFar.value=m.far):m.isFogExp2&&(p.fogDensity.value=m.density)}function s(p,m,_,M,y){m.isMeshBasicMaterial?r(p,m):m.isMeshLambertMaterial?(r(p,m),m.envMap&&(p.envMapIntensity.value=m.envMapIntensity)):m.isMeshToonMaterial?(r(p,m),f(p,m)):m.isMeshPhongMaterial?(r(p,m),h(p,m),m.envMap&&(p.envMapIntensity.value=m.envMapIntensity)):m.isMeshStandardMaterial?(r(p,m),u(p,m),m.isMeshPhysicalMaterial&&d(p,m,y)):m.isMeshMatcapMaterial?(r(p,m),g(p,m)):m.isMeshDepthMaterial?r(p,m):m.isMeshDistanceMaterial?(r(p,m),x(p,m)):m.isMeshNormalMaterial?r(p,m):m.isLineBasicMaterial?(o(p,m),m.isLineDashedMaterial&&a(p,m)):m.isPointsMaterial?l(p,m,_,M):m.isSpriteMaterial?c(p,m):m.isShadowMaterial?(p.color.value.copy(m.color),p.opacity.value=m.opacity):m.isShaderMaterial&&(m.uniformsNeedUpdate=!1)}function r(p,m){p.opacity.value=m.opacity,m.color&&p.diffuse.value.copy(m.color),m.emissive&&p.emissive.value.copy(m.emissive).multiplyScalar(m.emissiveIntensity),m.map&&(p.map.value=m.map,e(m.map,p.mapTransform)),m.alphaMap&&(p.alphaMap.value=m.alphaMap,e(m.alphaMap,p.alphaMapTransform)),m.bumpMap&&(p.bumpMap.value=m.bumpMap,e(m.bumpMap,p.bumpMapTransform),p.bumpScale.value=m.bumpScale,m.side===vn&&(p.bumpScale.value*=-1)),m.normalMap&&(p.normalMap.value=m.normalMap,e(m.normalMap,p.normalMapTransform),p.normalScale.value.copy(m.normalScale),m.side===vn&&p.normalScale.value.negate()),m.displacementMap&&(p.displacementMap.value=m.displacementMap,e(m.displacementMap,p.displacementMapTransform),p.displacementScale.value=m.displacementScale,p.displacementBias.value=m.displacementBias),m.emissiveMap&&(p.emissiveMap.value=m.emissiveMap,e(m.emissiveMap,p.emissiveMapTransform)),m.specularMap&&(p.specularMap.value=m.specularMap,e(m.specularMap,p.specularMapTransform)),m.alphaTest>0&&(p.alphaTest.value=m.alphaTest);const _=t.get(m),M=_.envMap,y=_.envMapRotation;M&&(p.envMap.value=M,Xi.copy(y),Xi.x*=-1,Xi.y*=-1,Xi.z*=-1,M.isCubeTexture&&M.isRenderTargetTexture===!1&&(Xi.y*=-1,Xi.z*=-1),p.envMapRotation.value.setFromMatrix4(r3.makeRotationFromEuler(Xi)),p.flipEnvMap.value=M.isCubeTexture&&M.isRenderTargetTexture===!1?-1:1,p.reflectivity.value=m.reflectivity,p.ior.value=m.ior,p.refractionRatio.value=m.refractionRatio),m.lightMap&&(p.lightMap.value=m.lightMap,p.lightMapIntensity.value=m.lightMapIntensity,e(m.lightMap,p.lightMapTransform)),m.aoMap&&(p.aoMap.value=m.aoMap,p.aoMapIntensity.value=m.aoMapIntensity,e(m.aoMap,p.aoMapTransform))}function o(p,m){p.diffuse.value.copy(m.color),p.opacity.value=m.opacity,m.map&&(p.map.value=m.map,e(m.map,p.mapTransform))}function a(p,m){p.dashSize.value=m.dashSize,p.totalSize.value=m.dashSize+m.gapSize,p.scale.value=m.scale}function l(p,m,_,M){p.diffuse.value.copy(m.color),p.opacity.value=m.opacity,p.size.value=m.size*_,p.scale.value=M*.5,m.map&&(p.map.value=m.map,e(m.map,p.uvTransform)),m.alphaMap&&(p.alphaMap.value=m.alphaMap,e(m.alphaMap,p.alphaMapTransform)),m.alphaTest>0&&(p.alphaTest.value=m.alphaTest)}function c(p,m){p.diffuse.value.copy(m.color),p.opacity.value=m.opacity,p.rotation.value=m.rotation,m.map&&(p.map.value=m.map,e(m.map,p.mapTransform)),m.alphaMap&&(p.alphaMap.value=m.alphaMap,e(m.alphaMap,p.alphaMapTransform)),m.alphaTest>0&&(p.alphaTest.value=m.alphaTest)}function h(p,m){p.specular.value.copy(m.specular),p.shininess.value=Math.max(m.shininess,1e-4)}function f(p,m){m.gradientMap&&(p.gradientMap.value=m.gradientMap)}function u(p,m){p.metalness.value=m.metalness,m.metalnessMap&&(p.metalnessMap.value=m.metalnessMap,e(m.metalnessMap,p.metalnessMapTransform)),p.roughness.value=m.roughness,m.roughnessMap&&(p.roughnessMap.value=m.roughnessMap,e(m.roughnessMap,p.roughnessMapTransform)),m.envMap&&(p.envMapIntensity.value=m.envMapIntensity)}function d(p,m,_){p.ior.value=m.ior,m.sheen>0&&(p.sheenColor.value.copy(m.sheenColor).multiplyScalar(m.sheen),p.sheenRoughness.value=m.sheenRoughness,m.sheenColorMap&&(p.sheenColorMap.value=m.sheenColorMap,e(m.sheenColorMap,p.sheenColorMapTransform)),m.sheenRoughnessMap&&(p.sheenRoughnessMap.value=m.sheenRoughnessMap,e(m.sheenRoughnessMap,p.sheenRoughnessMapTransform))),m.clearcoat>0&&(p.clearcoat.value=m.clearcoat,p.clearcoatRoughness.value=m.clearcoatRoughness,m.clearcoatMap&&(p.clearcoatMap.value=m.clearcoatMap,e(m.clearcoatMap,p.clearcoatMapTransform)),m.clearcoatRoughnessMap&&(p.clearcoatRoughnessMap.value=m.clearcoatRoughnessMap,e(m.clearcoatRoughnessMap,p.clearcoatRoughnessMapTransform)),m.clearcoatNormalMap&&(p.clearcoatNormalMap.value=m.clearcoatNormalMap,e(m.clearcoatNormalMap,p.clearcoatNormalMapTransform),p.clearcoatNormalScale.value.copy(m.clearcoatNormalScale),m.side===vn&&p.clearcoatNormalScale.value.negate())),m.dispersion>0&&(p.dispersion.value=m.dispersion),m.iridescence>0&&(p.iridescence.value=m.iridescence,p.iridescenceIOR.value=m.iridescenceIOR,p.iridescenceThicknessMinimum.value=m.iridescenceThicknessRange[0],p.iridescenceThicknessMaximum.value=m.iridescenceThicknessRange[1],m.iridescenceMap&&(p.iridescenceMap.value=m.iridescenceMap,e(m.iridescenceMap,p.iridescenceMapTransform)),m.iridescenceThicknessMap&&(p.iridescenceThicknessMap.value=m.iridescenceThicknessMap,e(m.iridescenceThicknessMap,p.iridescenceThicknessMapTransform))),m.transmission>0&&(p.transmission.value=m.transmission,p.transmissionSamplerMap.value=_.texture,p.transmissionSamplerSize.value.set(_.width,_.height),m.transmissionMap&&(p.transmissionMap.value=m.transmissionMap,e(m.transmissionMap,p.transmissionMapTransform)),p.thickness.value=m.thickness,m.thicknessMap&&(p.thicknessMap.value=m.thicknessMap,e(m.thicknessMap,p.thicknessMapTransform)),p.attenuationDistance.value=m.attenuationDistance,p.attenuationColor.value.copy(m.attenuationColor)),m.anisotropy>0&&(p.anisotropyVector.value.set(m.anisotropy*Math.cos(m.anisotropyRotation),m.anisotropy*Math.sin(m.anisotropyRotation)),m.anisotropyMap&&(p.anisotropyMap.value=m.anisotropyMap,e(m.anisotropyMap,p.anisotropyMapTransform))),p.specularIntensity.value=m.specularIntensity,p.specularColor.value.copy(m.specularColor),m.specularColorMap&&(p.specularColorMap.value=m.specularColorMap,e(m.specularColorMap,p.specularColorMapTransform)),m.specularIntensityMap&&(p.specularIntensityMap.value=m.specularIntensityMap,e(m.specularIntensityMap,p.specularIntensityMapTransform))}function g(p,m){m.matcap&&(p.matcap.value=m.matcap)}function x(p,m){const _=t.get(m).light;p.referencePosition.value.setFromMatrixPosition(_.matrixWorld),p.nearDistance.value=_.shadow.camera.near,p.farDistance.value=_.shadow.camera.far}return{refreshFogUniforms:n,refreshMaterialUniforms:s}}function a3(i,t,e,n){let s={},r={},o=[];const a=i.getParameter(i.MAX_UNIFORM_BUFFER_BINDINGS);function l(_,M){const y=M.program;n.uniformBlockBinding(_,y)}function c(_,M){let y=s[_.id];y===void 0&&(g(_),y=h(_),s[_.id]=y,_.addEventListener("dispose",p));const T=M.program;n.updateUBOMapping(_,T);const A=t.render.frame;r[_.id]!==A&&(u(_),r[_.id]=A)}function h(_){const M=f();_.__bindingPointIndex=M;const y=i.createBuffer(),T=_.__size,A=_.usage;return i.bindBuffer(i.UNIFORM_BUFFER,y),i.bufferData(i.UNIFORM_BUFFER,T,A),i.bindBuffer(i.UNIFORM_BUFFER,null),i.bindBufferBase(i.UNIFORM_BUFFER,M,y),y}function f(){for(let _=0;_<a;_++)if(o.indexOf(_)===-1)return o.push(_),_;return Me("WebGLRenderer: Maximum number of simultaneously usable uniforms groups reached."),0}function u(_){const M=s[_.id],y=_.uniforms,T=_.__cache;i.bindBuffer(i.UNIFORM_BUFFER,M);for(let A=0,C=y.length;A<C;A++){const v=Array.isArray(y[A])?y[A]:[y[A]];for(let b=0,F=v.length;b<F;b++){const P=v[b];if(d(P,A,b,T)===!0){const D=P.__offset,k=Array.isArray(P.value)?P.value:[P.value];let V=0;for(let N=0;N<k.length;N++){const I=k[N],U=x(I);typeof I=="number"||typeof I=="boolean"?(P.__data[0]=I,i.bufferSubData(i.UNIFORM_BUFFER,D+V,P.__data)):I.isMatrix3?(P.__data[0]=I.elements[0],P.__data[1]=I.elements[1],P.__data[2]=I.elements[2],P.__data[3]=0,P.__data[4]=I.elements[3],P.__data[5]=I.elements[4],P.__data[6]=I.elements[5],P.__data[7]=0,P.__data[8]=I.elements[6],P.__data[9]=I.elements[7],P.__data[10]=I.elements[8],P.__data[11]=0):(I.toArray(P.__data,V),V+=U.storage/Float32Array.BYTES_PER_ELEMENT)}i.bufferSubData(i.UNIFORM_BUFFER,D,P.__data)}}}i.bindBuffer(i.UNIFORM_BUFFER,null)}function d(_,M,y,T){const A=_.value,C=M+"_"+y;if(T[C]===void 0)return typeof A=="number"||typeof A=="boolean"?T[C]=A:T[C]=A.clone(),!0;{const v=T[C];if(typeof A=="number"||typeof A=="boolean"){if(v!==A)return T[C]=A,!0}else if(v.equals(A)===!1)return v.copy(A),!0}return!1}function g(_){const M=_.uniforms;let y=0;const T=16;for(let C=0,v=M.length;C<v;C++){const b=Array.isArray(M[C])?M[C]:[M[C]];for(let F=0,P=b.length;F<P;F++){const D=b[F],k=Array.isArray(D.value)?D.value:[D.value];for(let V=0,N=k.length;V<N;V++){const I=k[V],U=x(I),W=y%T,K=W%U.boundary,j=W+K;y+=K,j!==0&&T-j<U.storage&&(y+=T-j),D.__data=new Float32Array(U.storage/Float32Array.BYTES_PER_ELEMENT),D.__offset=y,y+=U.storage}}}const A=y%T;return A>0&&(y+=T-A),_.__size=y,_.__cache={},this}function x(_){const M={boundary:0,storage:0};return typeof _=="number"||typeof _=="boolean"?(M.boundary=4,M.storage=4):_.isVector2?(M.boundary=8,M.storage=8):_.isVector3||_.isColor?(M.boundary=16,M.storage=12):_.isVector4?(M.boundary=16,M.storage=16):_.isMatrix3?(M.boundary=48,M.storage=48):_.isMatrix4?(M.boundary=64,M.storage=64):_.isTexture?le("WebGLRenderer: Texture samplers can not be part of an uniforms group."):le("WebGLRenderer: Unsupported uniform value type.",_),M}function p(_){const M=_.target;M.removeEventListener("dispose",p);const y=o.indexOf(M.__bindingPointIndex);o.splice(y,1),i.deleteBuffer(s[M.id]),delete s[M.id],delete r[M.id]}function m(){for(const _ in s)i.deleteBuffer(s[_]);o=[],s={},r={}}return{bind:l,update:c,dispose:m}}const l3=new Uint16Array([12469,15057,12620,14925,13266,14620,13807,14376,14323,13990,14545,13625,14713,13328,14840,12882,14931,12528,14996,12233,15039,11829,15066,11525,15080,11295,15085,10976,15082,10705,15073,10495,13880,14564,13898,14542,13977,14430,14158,14124,14393,13732,14556,13410,14702,12996,14814,12596,14891,12291,14937,11834,14957,11489,14958,11194,14943,10803,14921,10506,14893,10278,14858,9960,14484,14039,14487,14025,14499,13941,14524,13740,14574,13468,14654,13106,14743,12678,14818,12344,14867,11893,14889,11509,14893,11180,14881,10751,14852,10428,14812,10128,14765,9754,14712,9466,14764,13480,14764,13475,14766,13440,14766,13347,14769,13070,14786,12713,14816,12387,14844,11957,14860,11549,14868,11215,14855,10751,14825,10403,14782,10044,14729,9651,14666,9352,14599,9029,14967,12835,14966,12831,14963,12804,14954,12723,14936,12564,14917,12347,14900,11958,14886,11569,14878,11247,14859,10765,14828,10401,14784,10011,14727,9600,14660,9289,14586,8893,14508,8533,15111,12234,15110,12234,15104,12216,15092,12156,15067,12010,15028,11776,14981,11500,14942,11205,14902,10752,14861,10393,14812,9991,14752,9570,14682,9252,14603,8808,14519,8445,14431,8145,15209,11449,15208,11451,15202,11451,15190,11438,15163,11384,15117,11274,15055,10979,14994,10648,14932,10343,14871,9936,14803,9532,14729,9218,14645,8742,14556,8381,14461,8020,14365,7603,15273,10603,15272,10607,15267,10619,15256,10631,15231,10614,15182,10535,15118,10389,15042,10167,14963,9787,14883,9447,14800,9115,14710,8665,14615,8318,14514,7911,14411,7507,14279,7198,15314,9675,15313,9683,15309,9712,15298,9759,15277,9797,15229,9773,15166,9668,15084,9487,14995,9274,14898,8910,14800,8539,14697,8234,14590,7790,14479,7409,14367,7067,14178,6621,15337,8619,15337,8631,15333,8677,15325,8769,15305,8871,15264,8940,15202,8909,15119,8775,15022,8565,14916,8328,14804,8009,14688,7614,14569,7287,14448,6888,14321,6483,14088,6171,15350,7402,15350,7419,15347,7480,15340,7613,15322,7804,15287,7973,15229,8057,15148,8012,15046,7846,14933,7611,14810,7357,14682,7069,14552,6656,14421,6316,14251,5948,14007,5528,15356,5942,15356,5977,15353,6119,15348,6294,15332,6551,15302,6824,15249,7044,15171,7122,15070,7050,14949,6861,14818,6611,14679,6349,14538,6067,14398,5651,14189,5311,13935,4958,15359,4123,15359,4153,15356,4296,15353,4646,15338,5160,15311,5508,15263,5829,15188,6042,15088,6094,14966,6001,14826,5796,14678,5543,14527,5287,14377,4985,14133,4586,13869,4257,15360,1563,15360,1642,15358,2076,15354,2636,15341,3350,15317,4019,15273,4429,15203,4732,15105,4911,14981,4932,14836,4818,14679,4621,14517,4386,14359,4156,14083,3795,13808,3437,15360,122,15360,137,15358,285,15355,636,15344,1274,15322,2177,15281,2765,15215,3223,15120,3451,14995,3569,14846,3567,14681,3466,14511,3305,14344,3121,14037,2800,13753,2467,15360,0,15360,1,15359,21,15355,89,15346,253,15325,479,15287,796,15225,1148,15133,1492,15008,1749,14856,1882,14685,1886,14506,1783,14324,1608,13996,1398,13702,1183]);let jn=null;function c3(){return jn===null&&(jn=new ks(l3,16,16,Os,vi),jn.name="DFG_LUT",jn.minFilter=Ke,jn.magFilter=Ke,jn.wrapS=pi,jn.wrapT=pi,jn.generateMipmaps=!1,jn.needsUpdate=!0),jn}class h3{constructor(t={}){const{canvas:e=Uu(),context:n=null,depth:s=!0,stencil:r=!1,alpha:o=!1,antialias:a=!1,premultipliedAlpha:l=!0,preserveDrawingBuffer:c=!1,powerPreference:h="default",failIfMajorPerformanceCaveat:f=!1,reversedDepthBuffer:u=!1,outputBufferType:d=Dn}=t;this.isWebGLRenderer=!0;let g;if(n!==null){if(typeof WebGLRenderingContext<"u"&&n instanceof WebGLRenderingContext)throw new Error("THREE.WebGLRenderer: WebGL 1 is not supported since r163.");g=n.getContextAttributes().alpha}else g=o;const x=d,p=new Set([q0,X0,W0]),m=new Set([Dn,ei,Sr,br,G0,H0]),_=new Uint32Array(4),M=new Int32Array(4);let y=null,T=null;const A=[],C=[];let v=null;this.domElement=e,this.debug={checkShaderErrors:!0,onShaderError:null},this.autoClear=!0,this.autoClearColor=!0,this.autoClearDepth=!0,this.autoClearStencil=!0,this.sortObjects=!0,this.clippingPlanes=[],this.localClippingEnabled=!1,this.toneMapping=Qn,this.toneMappingExposure=1,this.transmissionResolutionScale=1;const b=this;let F=!1;this._outputColorSpace=hn;let P=0,D=0,k=null,V=-1,N=null;const I=new Be,U=new Be;let W=null;const K=new oe(0);let j=0,ut=e.width,xt=e.height,Ct=1,Lt=null,Yt=null;const ot=new Be(0,0,ut,xt),pt=new Be(0,0,ut,xt);let vt=!1;const Ut=new $0;let q=!1,H=!1;const mt=new Ee,dt=new O,J=new Be,at={background:null,fog:null,environment:null,overrideMaterial:null,isScene:!0};let Q=!1;function lt(){return k===null?Ct:1}let R=n;function yt(E,X){return e.getContext(E,X)}try{const E={alpha:!0,depth:s,stencil:r,antialias:a,premultipliedAlpha:l,preserveDrawingBuffer:c,powerPreference:h,failIfMajorPerformanceCaveat:f};if("setAttribute"in e&&e.setAttribute("data-engine",`three.js r${B0}`),e.addEventListener("webglcontextlost",zt,!1),e.addEventListener("webglcontextrestored",se,!1),e.addEventListener("webglcontextcreationerror",ue,!1),R===null){const X="webgl2";if(R=yt(X,E),R===null)throw yt(X)?new Error("Error creating WebGL context with your selected attributes."):new Error("Error creating WebGL context.")}}catch(E){throw Me("WebGLRenderer: "+E.message),E}let L,$,B,w,S,z,Z,tt,ct,gt,_t,Dt,Bt,St,ht,It,kt,Ft,Xt,Y,Pt,Et,Ot;function bt(){L=new h2(R),L.init(),Pt=new t3(R,L),$=new n2(R,L,t,Pt),B=new $m(R,L),$.reversedDepthBuffer&&u&&B.buffers.depth.setReversed(!0),w=new d2(R),S=new zm,z=new Qm(R,L,B,S,$,Pt,w),Z=new c2(b),tt=new _1(R),Et=new t2(R,tt),ct=new u2(R,tt,w,Et),gt=new m2(R,ct,tt,Et,w),Ft=new p2(R,$,z),ht=new i2(S),_t=new Om(b,Z,L,$,Et,ht),Dt=new o3(b,S),Bt=new km,St=new qm(L),kt=new Qp(b,Z,B,gt,g,l),It=new Jm(b,gt,$),Ot=new a3(R,w,$,B),Xt=new e2(R,L,w),Y=new f2(R,L,w),w.programs=_t.programs,b.capabilities=$,b.extensions=L,b.properties=S,b.renderLists=Bt,b.shadowMap=It,b.state=B,b.info=w}bt(),x!==Dn&&(v=new x2(x,e.width,e.height,s,r));const ft=new s3(b,R);this.xr=ft,this.getContext=function(){return R},this.getContextAttributes=function(){return R.getContextAttributes()},this.forceContextLoss=function(){const E=L.get("WEBGL_lose_context");E&&E.loseContext()},this.forceContextRestore=function(){const E=L.get("WEBGL_lose_context");E&&E.restoreContext()},this.getPixelRatio=function(){return Ct},this.setPixelRatio=function(E){E!==void 0&&(Ct=E,this.setSize(ut,xt,!1))},this.getSize=function(E){return E.set(ut,xt)},this.setSize=function(E,X,it=!0){if(ft.isPresenting){le("WebGLRenderer: Can't change size while VR device is presenting.");return}ut=E,xt=X,e.width=Math.floor(E*Ct),e.height=Math.floor(X*Ct),it===!0&&(e.style.width=E+"px",e.style.height=X+"px"),v!==null&&v.setSize(e.width,e.height),this.setViewport(0,0,E,X)},this.getDrawingBufferSize=function(E){return E.set(ut*Ct,xt*Ct).floor()},this.setDrawingBufferSize=function(E,X,it){ut=E,xt=X,Ct=it,e.width=Math.floor(E*it),e.height=Math.floor(X*it),this.setViewport(0,0,E,X)},this.setEffects=function(E){if(x===Dn){console.error("THREE.WebGLRenderer: setEffects() requires outputBufferType set to HalfFloatType or FloatType.");return}if(E){for(let X=0;X<E.length;X++)if(E[X].isOutputPass===!0){console.warn("THREE.WebGLRenderer: OutputPass is not needed in setEffects(). Tone mapping and color space conversion are applied automatically.");break}}v.setEffects(E||[])},this.getCurrentViewport=function(E){return E.copy(I)},this.getViewport=function(E){return E.copy(ot)},this.setViewport=function(E,X,it,rt){E.isVector4?ot.set(E.x,E.y,E.z,E.w):ot.set(E,X,it,rt),B.viewport(I.copy(ot).multiplyScalar(Ct).round())},this.getScissor=function(E){return E.copy(pt)},this.setScissor=function(E,X,it,rt){E.isVector4?pt.set(E.x,E.y,E.z,E.w):pt.set(E,X,it,rt),B.scissor(U.copy(pt).multiplyScalar(Ct).round())},this.getScissorTest=function(){return vt},this.setScissorTest=function(E){B.setScissorTest(vt=E)},this.setOpaqueSort=function(E){Lt=E},this.setTransparentSort=function(E){Yt=E},this.getClearColor=function(E){return E.copy(kt.getClearColor())},this.setClearColor=function(){kt.setClearColor(...arguments)},this.getClearAlpha=function(){return kt.getClearAlpha()},this.setClearAlpha=function(){kt.setClearAlpha(...arguments)},this.clear=function(E=!0,X=!0,it=!0){let rt=0;if(E){let st=!1;if(k!==null){const Vt=k.texture.format;st=p.has(Vt)}if(st){const Vt=k.texture.type,qt=m.has(Vt),Ht=kt.getClearColor(),Zt=kt.getClearAlpha(),Kt=Ht.r,he=Ht.g,fe=Ht.b;qt?(_[0]=Kt,_[1]=he,_[2]=fe,_[3]=Zt,R.clearBufferuiv(R.COLOR,0,_)):(M[0]=Kt,M[1]=he,M[2]=fe,M[3]=Zt,R.clearBufferiv(R.COLOR,0,M))}else rt|=R.COLOR_BUFFER_BIT}X&&(rt|=R.DEPTH_BUFFER_BIT),it&&(rt|=R.STENCIL_BUFFER_BIT,this.state.buffers.stencil.setMask(4294967295)),rt!==0&&R.clear(rt)},this.clearColor=function(){this.clear(!0,!1,!1)},this.clearDepth=function(){this.clear(!1,!0,!1)},this.clearStencil=function(){this.clear(!1,!1,!0)},this.dispose=function(){e.removeEventListener("webglcontextlost",zt,!1),e.removeEventListener("webglcontextrestored",se,!1),e.removeEventListener("webglcontextcreationerror",ue,!1),kt.dispose(),Bt.dispose(),St.dispose(),S.dispose(),Z.dispose(),gt.dispose(),Et.dispose(),Ot.dispose(),_t.dispose(),ft.dispose(),ft.removeEventListener("sessionstart",ri),ft.removeEventListener("sessionend",oi),En.stop()};function zt(E){E.preventDefault(),Ml("WebGLRenderer: Context Lost."),F=!0}function se(){Ml("WebGLRenderer: Context Restored."),F=!1;const E=w.autoReset,X=It.enabled,it=It.autoUpdate,rt=It.needsUpdate,st=It.type;bt(),w.autoReset=E,It.enabled=X,It.autoUpdate=it,It.needsUpdate=rt,It.type=st}function ue(E){Me("WebGLRenderer: A WebGL context could not be created. Reason: ",E.statusMessage)}function ce(E){const X=E.target;X.removeEventListener("dispose",ce),ae(X)}function ae(E){qe(E),S.remove(E)}function qe(E){const X=S.get(E).programs;X!==void 0&&(X.forEach(function(it){_t.releaseProgram(it)}),E.isShaderMaterial&&_t.releaseShaderCache(E))}this.renderBufferDirect=function(E,X,it,rt,st,Vt){X===null&&(X=at);const qt=st.isMesh&&st.matrixWorld.determinant()<0,Ht=Rt(E,X,it,rt,st);B.setMaterial(rt,qt);let Zt=it.index,Kt=1;if(rt.wireframe===!0){if(Zt=ct.getWireframeAttribute(it),Zt===void 0)return;Kt=2}const he=it.drawRange,fe=it.attributes.position;let ie=he.start*Kt,Te=(he.start+he.count)*Kt;Vt!==null&&(ie=Math.max(ie,Vt.start*Kt),Te=Math.min(Te,(Vt.start+Vt.count)*Kt)),Zt!==null?(ie=Math.max(ie,0),Te=Math.min(Te,Zt.count)):fe!=null&&(ie=Math.max(ie,0),Te=Math.min(Te,fe.count));const Ge=Te-ie;if(Ge<0||Ge===1/0)return;Et.setup(st,rt,Ht,it,Zt);let ze,Ae=Xt;if(Zt!==null&&(ze=tt.get(Zt),Ae=Y,Ae.setIndex(ze)),st.isMesh)rt.wireframe===!0?(B.setLineWidth(rt.wireframeLinewidth*lt()),Ae.setMode(R.LINES)):Ae.setMode(R.TRIANGLES);else if(st.isLine){let an=rt.linewidth;an===void 0&&(an=1),B.setLineWidth(an*lt()),st.isLineSegments?Ae.setMode(R.LINES):st.isLineLoop?Ae.setMode(R.LINE_LOOP):Ae.setMode(R.LINE_STRIP)}else st.isPoints?Ae.setMode(R.POINTS):st.isSprite&&Ae.setMode(R.TRIANGLES);if(st.isBatchedMesh)if(st._multiDrawInstances!==null)Co("WebGLRenderer: renderMultiDrawInstances has been deprecated and will be removed in r184. Append to renderMultiDraw arguments and use indirection."),Ae.renderMultiDrawInstances(st._multiDrawStarts,st._multiDrawCounts,st._multiDrawCount,st._multiDrawInstances);else if(L.get("WEBGL_multi_draw"))Ae.renderMultiDraw(st._multiDrawStarts,st._multiDrawCounts,st._multiDrawCount);else{const an=st._multiDrawStarts,ne=st._multiDrawCounts,Tn=st._multiDrawCount,be=Zt?tt.get(Zt).bytesPerElement:1,Bn=S.get(rt).currentProgram.getUniforms();for(let qn=0;qn<Tn;qn++)Bn.setValue(R,"_gl_DrawID",qn),Ae.render(an[qn]/be,ne[qn])}else if(st.isInstancedMesh)Ae.renderInstances(ie,Ge,st.count);else if(it.isInstancedBufferGeometry){const an=it._maxInstanceCount!==void 0?it._maxInstanceCount:1/0,ne=Math.min(it.instanceCount,an);Ae.renderInstances(ie,Ge,ne)}else Ae.render(ie,Ge)};function Se(E,X,it){E.transparent===!0&&E.side===Fe&&E.forceSinglePass===!1?(E.side=vn,E.needsUpdate=!0,Mt(E,X,it),E.side=Oi,E.needsUpdate=!0,Mt(E,X,it),E.side=Fe):Mt(E,X,it)}this.compile=function(E,X,it=null){it===null&&(it=E),T=St.get(it),T.init(X),C.push(T),it.traverseVisible(function(st){st.isLight&&st.layers.test(X.layers)&&(T.pushLight(st),st.castShadow&&T.pushShadow(st))}),E!==it&&E.traverseVisible(function(st){st.isLight&&st.layers.test(X.layers)&&(T.pushLight(st),st.castShadow&&T.pushShadow(st))}),T.setupLights();const rt=new Set;return E.traverse(function(st){if(!(st.isMesh||st.isPoints||st.isLine||st.isSprite))return;const Vt=st.material;if(Vt)if(Array.isArray(Vt))for(let qt=0;qt<Vt.length;qt++){const Ht=Vt[qt];Se(Ht,it,st),rt.add(Ht)}else Se(Vt,it,st),rt.add(Vt)}),T=C.pop(),rt},this.compileAsync=function(E,X,it=null){const rt=this.compile(E,X,it);return new Promise(st=>{function Vt(){if(rt.forEach(function(qt){S.get(qt).currentProgram.isReady()&&rt.delete(qt)}),rt.size===0){st(E);return}setTimeout(Vt,10)}L.get("KHR_parallel_shader_compile")!==null?Vt():setTimeout(Vt,10)})};let Ve=null;function Ye(E){Ve&&Ve(E)}function ri(){En.stop()}function oi(){En.start()}const En=new Ih;En.setAnimationLoop(Ye),typeof self<"u"&&En.setContext(self),this.setAnimationLoop=function(E){Ve=E,ft.setAnimationLoop(E),E===null?En.stop():En.start()},ft.addEventListener("sessionstart",ri),ft.addEventListener("sessionend",oi),this.render=function(E,X){if(X!==void 0&&X.isCamera!==!0){Me("WebGLRenderer.render: camera is not an instance of THREE.Camera.");return}if(F===!0)return;const it=ft.enabled===!0&&ft.isPresenting===!0,rt=v!==null&&(k===null||it)&&v.begin(b,k);if(E.matrixWorldAutoUpdate===!0&&E.updateMatrixWorld(),X.parent===null&&X.matrixWorldAutoUpdate===!0&&X.updateMatrixWorld(),ft.enabled===!0&&ft.isPresenting===!0&&(v===null||v.isCompositing()===!1)&&(ft.cameraAutoUpdate===!0&&ft.updateCamera(X),X=ft.getCamera()),E.isScene===!0&&E.onBeforeRender(b,E,X,k),T=St.get(E,C.length),T.init(X),C.push(T),mt.multiplyMatrices(X.projectionMatrix,X.matrixWorldInverse),Ut.setFromProjectionMatrix(mt,$n,X.reversedDepth),H=this.localClippingEnabled,q=ht.init(this.clippingPlanes,H),y=Bt.get(E,A.length),y.init(),A.push(y),ft.enabled===!0&&ft.isPresenting===!0){const qt=b.xr.getDepthSensingMesh();qt!==null&&os(qt,X,-1/0,b.sortObjects)}os(E,X,0,b.sortObjects),y.finish(),b.sortObjects===!0&&y.sort(Lt,Yt),Q=ft.enabled===!1||ft.isPresenting===!1||ft.hasDepthSensing()===!1,Q&&kt.addToRenderList(y,E),this.info.render.frame++,q===!0&&ht.beginShadows();const st=T.state.shadowsArray;if(It.render(st,E,X),q===!0&&ht.endShadows(),this.info.autoReset===!0&&this.info.reset(),(rt&&v.hasRenderPass())===!1){const qt=y.opaque,Ht=y.transmissive;if(T.setupLights(),X.isArrayCamera){const Zt=X.cameras;if(Ht.length>0)for(let Kt=0,he=Zt.length;Kt<he;Kt++){const fe=Zt[Kt];G(qt,Ht,E,fe)}Q&&kt.render(E);for(let Kt=0,he=Zt.length;Kt<he;Kt++){const fe=Zt[Kt];js(y,E,fe,fe.viewport)}}else Ht.length>0&&G(qt,Ht,E,X),Q&&kt.render(E),js(y,E,X)}k!==null&&D===0&&(z.updateMultisampleRenderTarget(k),z.updateRenderTargetMipmap(k)),rt&&v.end(b),E.isScene===!0&&E.onAfterRender(b,E,X),Et.resetDefaultState(),V=-1,N=null,C.pop(),C.length>0?(T=C[C.length-1],q===!0&&ht.setGlobalState(b.clippingPlanes,T.state.camera)):T=null,A.pop(),A.length>0?y=A[A.length-1]:y=null};function os(E,X,it,rt){if(E.visible===!1)return;if(E.layers.test(X.layers)){if(E.isGroup)it=E.renderOrder;else if(E.isLOD)E.autoUpdate===!0&&E.update(X);else if(E.isLight)T.pushLight(E),E.castShadow&&T.pushShadow(E);else if(E.isSprite){if(!E.frustumCulled||Ut.intersectsSprite(E)){rt&&J.setFromMatrixPosition(E.matrixWorld).applyMatrix4(mt);const qt=gt.update(E),Ht=E.material;Ht.visible&&y.push(E,qt,Ht,it,J.z,null)}}else if((E.isMesh||E.isLine||E.isPoints)&&(!E.frustumCulled||Ut.intersectsObject(E))){const qt=gt.update(E),Ht=E.material;if(rt&&(E.boundingSphere!==void 0?(E.boundingSphere===null&&E.computeBoundingSphere(),J.copy(E.boundingSphere.center)):(qt.boundingSphere===null&&qt.computeBoundingSphere(),J.copy(qt.boundingSphere.center)),J.applyMatrix4(E.matrixWorld).applyMatrix4(mt)),Array.isArray(Ht)){const Zt=qt.groups;for(let Kt=0,he=Zt.length;Kt<he;Kt++){const fe=Zt[Kt],ie=Ht[fe.materialIndex];ie&&ie.visible&&y.push(E,qt,ie,it,J.z,fe)}}else Ht.visible&&y.push(E,qt,Ht,it,J.z,null)}}const Vt=E.children;for(let qt=0,Ht=Vt.length;qt<Ht;qt++)os(Vt[qt],X,it,rt)}function js(E,X,it,rt){const{opaque:st,transmissive:Vt,transparent:qt}=E;T.setupLightsView(it),q===!0&&ht.setGlobalState(b.clippingPlanes,it),rt&&B.viewport(I.copy(rt)),st.length>0&&et(st,X,it),Vt.length>0&&et(Vt,X,it),qt.length>0&&et(qt,X,it),B.buffers.depth.setTest(!0),B.buffers.depth.setMask(!0),B.buffers.color.setMask(!0),B.setPolygonOffset(!1)}function G(E,X,it,rt){if((it.isScene===!0?it.overrideMaterial:null)!==null)return;if(T.state.transmissionRenderTarget[rt.id]===void 0){const ie=L.has("EXT_color_buffer_half_float")||L.has("EXT_color_buffer_float");T.state.transmissionRenderTarget[rt.id]=new ti(1,1,{generateMipmaps:!0,type:ie?vi:Dn,minFilter:Ii,samples:Math.max(4,$.samples),stencilBuffer:r,resolveDepthBuffer:!1,resolveStencilBuffer:!1,colorSpace:ye.workingColorSpace})}const Vt=T.state.transmissionRenderTarget[rt.id],qt=rt.viewport||I;Vt.setSize(qt.z*b.transmissionResolutionScale,qt.w*b.transmissionResolutionScale);const Ht=b.getRenderTarget(),Zt=b.getActiveCubeFace(),Kt=b.getActiveMipmapLevel();b.setRenderTarget(Vt),b.getClearColor(K),j=b.getClearAlpha(),j<1&&b.setClearColor(16777215,.5),b.clear(),Q&&kt.render(it);const he=b.toneMapping;b.toneMapping=Qn;const fe=rt.viewport;if(rt.viewport!==void 0&&(rt.viewport=void 0),T.setupLightsView(rt),q===!0&&ht.setGlobalState(b.clippingPlanes,rt),et(E,it,rt),z.updateMultisampleRenderTarget(Vt),z.updateRenderTargetMipmap(Vt),L.has("WEBGL_multisampled_render_to_texture")===!1){let ie=!1;for(let Te=0,Ge=X.length;Te<Ge;Te++){const ze=X[Te],{object:Ae,geometry:an,material:ne,group:Tn}=ze;if(ne.side===Fe&&Ae.layers.test(rt.layers)){const be=ne.side;ne.side=vn,ne.needsUpdate=!0,nt(Ae,it,rt,an,ne,Tn),ne.side=be,ne.needsUpdate=!0,ie=!0}}ie===!0&&(z.updateMultisampleRenderTarget(Vt),z.updateRenderTargetMipmap(Vt))}b.setRenderTarget(Ht,Zt,Kt),b.setClearColor(K,j),fe!==void 0&&(rt.viewport=fe),b.toneMapping=he}function et(E,X,it){const rt=X.isScene===!0?X.overrideMaterial:null;for(let st=0,Vt=E.length;st<Vt;st++){const qt=E[st],{object:Ht,geometry:Zt,group:Kt}=qt;let he=qt.material;he.allowOverride===!0&&rt!==null&&(he=rt),Ht.layers.test(it.layers)&&nt(Ht,X,it,Zt,he,Kt)}}function nt(E,X,it,rt,st,Vt){E.onBeforeRender(b,X,it,rt,st,Vt),E.modelViewMatrix.multiplyMatrices(it.matrixWorldInverse,E.matrixWorld),E.normalMatrix.getNormalMatrix(E.modelViewMatrix),st.onBeforeRender(b,X,it,rt,E,Vt),st.transparent===!0&&st.side===Fe&&st.forceSinglePass===!1?(st.side=vn,st.needsUpdate=!0,b.renderBufferDirect(it,X,rt,st,E,Vt),st.side=Oi,st.needsUpdate=!0,b.renderBufferDirect(it,X,rt,st,E,Vt),st.side=Fe):b.renderBufferDirect(it,X,rt,st,E,Vt),E.onAfterRender(b,X,it,rt,st,Vt)}function Mt(E,X,it){X.isScene!==!0&&(X=at);const rt=S.get(E),st=T.state.lights,Vt=T.state.shadowsArray,qt=st.state.version,Ht=_t.getParameters(E,st.state,Vt,X,it),Zt=_t.getProgramCacheKey(Ht);let Kt=rt.programs;rt.environment=E.isMeshStandardMaterial||E.isMeshLambertMaterial||E.isMeshPhongMaterial?X.environment:null,rt.fog=X.fog;const he=E.isMeshStandardMaterial||E.isMeshLambertMaterial&&!E.envMap||E.isMeshPhongMaterial&&!E.envMap;rt.envMap=Z.get(E.envMap||rt.environment,he),rt.envMapRotation=rt.environment!==null&&E.envMap===null?X.environmentRotation:E.envMapRotation,Kt===void 0&&(E.addEventListener("dispose",ce),Kt=new Map,rt.programs=Kt);let fe=Kt.get(Zt);if(fe!==void 0){if(rt.currentProgram===fe&&rt.lightsStateVersion===qt)return At(E,Ht),fe}else Ht.uniforms=_t.getUniforms(E),E.onBeforeCompile(Ht,b),fe=_t.acquireProgram(Ht,Zt),Kt.set(Zt,fe),rt.uniforms=Ht.uniforms;const ie=rt.uniforms;return(!E.isShaderMaterial&&!E.isRawShaderMaterial||E.clipping===!0)&&(ie.clippingPlanes=ht.uniform),At(E,Ht),rt.needsLights=jt(E),rt.lightsStateVersion=qt,rt.needsLights&&(ie.ambientLightColor.value=st.state.ambient,ie.lightProbe.value=st.state.probe,ie.directionalLights.value=st.state.directional,ie.directionalLightShadows.value=st.state.directionalShadow,ie.spotLights.value=st.state.spot,ie.spotLightShadows.value=st.state.spotShadow,ie.rectAreaLights.value=st.state.rectArea,ie.ltc_1.value=st.state.rectAreaLTC1,ie.ltc_2.value=st.state.rectAreaLTC2,ie.pointLights.value=st.state.point,ie.pointLightShadows.value=st.state.pointShadow,ie.hemisphereLights.value=st.state.hemi,ie.directionalShadowMatrix.value=st.state.directionalShadowMatrix,ie.spotLightMatrix.value=st.state.spotLightMatrix,ie.spotLightMap.value=st.state.spotLightMap,ie.pointShadowMatrix.value=st.state.pointShadowMatrix),rt.currentProgram=fe,rt.uniformsList=null,fe}function wt(E){if(E.uniformsList===null){const X=E.currentProgram.getUniforms();E.uniformsList=yo.seqWithValue(X.seq,E.uniforms)}return E.uniformsList}function At(E,X){const it=S.get(E);it.outputColorSpace=X.outputColorSpace,it.batching=X.batching,it.batchingColor=X.batchingColor,it.instancing=X.instancing,it.instancingColor=X.instancingColor,it.instancingMorph=X.instancingMorph,it.skinning=X.skinning,it.morphTargets=X.morphTargets,it.morphNormals=X.morphNormals,it.morphColors=X.morphColors,it.morphTargetsCount=X.morphTargetsCount,it.numClippingPlanes=X.numClippingPlanes,it.numIntersection=X.numClipIntersection,it.vertexAlphas=X.vertexAlphas,it.vertexTangents=X.vertexTangents,it.toneMapping=X.toneMapping}function Rt(E,X,it,rt,st){X.isScene!==!0&&(X=at),z.resetTextureUnits();const Vt=X.fog,qt=rt.isMeshStandardMaterial||rt.isMeshLambertMaterial||rt.isMeshPhongMaterial?X.environment:null,Ht=k===null?b.outputColorSpace:k.isXRRenderTarget===!0?k.texture.colorSpace:zs,Zt=rt.isMeshStandardMaterial||rt.isMeshLambertMaterial&&!rt.envMap||rt.isMeshPhongMaterial&&!rt.envMap,Kt=Z.get(rt.envMap||qt,Zt),he=rt.vertexColors===!0&&!!it.attributes.color&&it.attributes.color.itemSize===4,fe=!!it.attributes.tangent&&(!!rt.normalMap||rt.anisotropy>0),ie=!!it.morphAttributes.position,Te=!!it.morphAttributes.normal,Ge=!!it.morphAttributes.color;let ze=Qn;rt.toneMapped&&(k===null||k.isXRRenderTarget===!0)&&(ze=b.toneMapping);const Ae=it.morphAttributes.position||it.morphAttributes.normal||it.morphAttributes.color,an=Ae!==void 0?Ae.length:0,ne=S.get(rt),Tn=T.state.lights;if(q===!0&&(H===!0||E!==N)){const Qe=E===N&&rt.id===V;ht.setState(rt,E,Qe)}let be=!1;rt.version===ne.__version?(ne.needsLights&&ne.lightsStateVersion!==Tn.state.version||ne.outputColorSpace!==Ht||st.isBatchedMesh&&ne.batching===!1||!st.isBatchedMesh&&ne.batching===!0||st.isBatchedMesh&&ne.batchingColor===!0&&st.colorTexture===null||st.isBatchedMesh&&ne.batchingColor===!1&&st.colorTexture!==null||st.isInstancedMesh&&ne.instancing===!1||!st.isInstancedMesh&&ne.instancing===!0||st.isSkinnedMesh&&ne.skinning===!1||!st.isSkinnedMesh&&ne.skinning===!0||st.isInstancedMesh&&ne.instancingColor===!0&&st.instanceColor===null||st.isInstancedMesh&&ne.instancingColor===!1&&st.instanceColor!==null||st.isInstancedMesh&&ne.instancingMorph===!0&&st.morphTexture===null||st.isInstancedMesh&&ne.instancingMorph===!1&&st.morphTexture!==null||ne.envMap!==Kt||rt.fog===!0&&ne.fog!==Vt||ne.numClippingPlanes!==void 0&&(ne.numClippingPlanes!==ht.numPlanes||ne.numIntersection!==ht.numIntersection)||ne.vertexAlphas!==he||ne.vertexTangents!==fe||ne.morphTargets!==ie||ne.morphNormals!==Te||ne.morphColors!==Ge||ne.toneMapping!==ze||ne.morphTargetsCount!==an)&&(be=!0):(be=!0,ne.__version=rt.version);let Bn=ne.currentProgram;be===!0&&(Bn=Mt(rt,X,st));let qn=!1,Bi=!1,as=!1;const Pe=Bn.getUniforms(),sn=ne.uniforms;if(B.useProgram(Bn.program)&&(qn=!0,Bi=!0,as=!0),rt.id!==V&&(V=rt.id,Bi=!0),qn||N!==E){B.buffers.depth.getReversed()&&E.reversedDepth!==!0&&(E._reversedDepth=!0,E.updateProjectionMatrix()),Pe.setValue(R,"projectionMatrix",E.projectionMatrix),Pe.setValue(R,"viewMatrix",E.matrixWorldInverse);const Si=Pe.map.cameraPosition;Si!==void 0&&Si.setValue(R,dt.setFromMatrixPosition(E.matrixWorld)),$.logarithmicDepthBuffer&&Pe.setValue(R,"logDepthBufFC",2/(Math.log(E.far+1)/Math.LN2)),(rt.isMeshPhongMaterial||rt.isMeshToonMaterial||rt.isMeshLambertMaterial||rt.isMeshBasicMaterial||rt.isMeshStandardMaterial||rt.isShaderMaterial)&&Pe.setValue(R,"isOrthographic",E.isOrthographicCamera===!0),N!==E&&(N=E,Bi=!0,as=!0)}if(ne.needsLights&&(Tn.state.directionalShadowMap.length>0&&Pe.setValue(R,"directionalShadowMap",Tn.state.directionalShadowMap,z),Tn.state.spotShadowMap.length>0&&Pe.setValue(R,"spotShadowMap",Tn.state.spotShadowMap,z),Tn.state.pointShadowMap.length>0&&Pe.setValue(R,"pointShadowMap",Tn.state.pointShadowMap,z)),st.isSkinnedMesh){Pe.setOptional(R,st,"bindMatrix"),Pe.setOptional(R,st,"bindMatrixInverse");const Qe=st.skeleton;Qe&&(Qe.boneTexture===null&&Qe.computeBoneTexture(),Pe.setValue(R,"boneTexture",Qe.boneTexture,z))}st.isBatchedMesh&&(Pe.setOptional(R,st,"batchingTexture"),Pe.setValue(R,"batchingTexture",st._matricesTexture,z),Pe.setOptional(R,st,"batchingIdTexture"),Pe.setValue(R,"batchingIdTexture",st._indirectTexture,z),Pe.setOptional(R,st,"batchingColorTexture"),st._colorsTexture!==null&&Pe.setValue(R,"batchingColorTexture",st._colorsTexture,z));const yi=it.morphAttributes;if((yi.position!==void 0||yi.normal!==void 0||yi.color!==void 0)&&Ft.update(st,it,Bn),(Bi||ne.receiveShadow!==st.receiveShadow)&&(ne.receiveShadow=st.receiveShadow,Pe.setValue(R,"receiveShadow",st.receiveShadow)),(rt.isMeshStandardMaterial||rt.isMeshLambertMaterial||rt.isMeshPhongMaterial)&&rt.envMap===null&&X.environment!==null&&(sn.envMapIntensity.value=X.environmentIntensity),sn.dfgLUT!==void 0&&(sn.dfgLUT.value=c3()),Bi&&(Pe.setValue(R,"toneMappingExposure",b.toneMappingExposure),ne.needsLights&&Nt(sn,as),Vt&&rt.fog===!0&&Dt.refreshFogUniforms(sn,Vt),Dt.refreshMaterialUniforms(sn,rt,Ct,xt,T.state.transmissionRenderTarget[E.id]),yo.upload(R,wt(ne),sn,z)),rt.isShaderMaterial&&rt.uniformsNeedUpdate===!0&&(yo.upload(R,wt(ne),sn,z),rt.uniformsNeedUpdate=!1),rt.isSpriteMaterial&&Pe.setValue(R,"center",st.center),Pe.setValue(R,"modelViewMatrix",st.modelViewMatrix),Pe.setValue(R,"normalMatrix",st.normalMatrix),Pe.setValue(R,"modelMatrix",st.matrixWorld),rt.isShaderMaterial||rt.isRawShaderMaterial){const Qe=rt.uniformsGroups;for(let Si=0,ls=Qe.length;Si<ls;Si++){const fl=Qe[Si];Ot.update(fl,Bn),Ot.bind(fl,Bn)}}return Bn}function Nt(E,X){E.ambientLightColor.needsUpdate=X,E.lightProbe.needsUpdate=X,E.directionalLights.needsUpdate=X,E.directionalLightShadows.needsUpdate=X,E.pointLights.needsUpdate=X,E.pointLightShadows.needsUpdate=X,E.spotLights.needsUpdate=X,E.spotLightShadows.needsUpdate=X,E.rectAreaLights.needsUpdate=X,E.hemisphereLights.needsUpdate=X}function jt(E){return E.isMeshLambertMaterial||E.isMeshToonMaterial||E.isMeshPhongMaterial||E.isMeshStandardMaterial||E.isShadowMaterial||E.isShaderMaterial&&E.lights===!0}this.getActiveCubeFace=function(){return P},this.getActiveMipmapLevel=function(){return D},this.getRenderTarget=function(){return k},this.setRenderTargetTextures=function(E,X,it){const rt=S.get(E);rt.__autoAllocateDepthBuffer=E.resolveDepthBuffer===!1,rt.__autoAllocateDepthBuffer===!1&&(rt.__useRenderToTexture=!1),S.get(E.texture).__webglTexture=X,S.get(E.depthTexture).__webglTexture=rt.__autoAllocateDepthBuffer?void 0:it,rt.__hasExternalTextures=!0},this.setRenderTargetFramebuffer=function(E,X){const it=S.get(E);it.__webglFramebuffer=X,it.__useDefaultFramebuffer=X===void 0};const te=R.createFramebuffer();this.setRenderTarget=function(E,X=0,it=0){k=E,P=X,D=it;let rt=null,st=!1,Vt=!1;if(E){const Ht=S.get(E);if(Ht.__useDefaultFramebuffer!==void 0){B.bindFramebuffer(R.FRAMEBUFFER,Ht.__webglFramebuffer),I.copy(E.viewport),U.copy(E.scissor),W=E.scissorTest,B.viewport(I),B.scissor(U),B.setScissorTest(W),V=-1;return}else if(Ht.__webglFramebuffer===void 0)z.setupRenderTarget(E);else if(Ht.__hasExternalTextures)z.rebindTextures(E,S.get(E.texture).__webglTexture,S.get(E.depthTexture).__webglTexture);else if(E.depthBuffer){const he=E.depthTexture;if(Ht.__boundDepthTexture!==he){if(he!==null&&S.has(he)&&(E.width!==he.image.width||E.height!==he.image.height))throw new Error("WebGLRenderTarget: Attached DepthTexture is initialized to the incorrect size.");z.setupDepthRenderbuffer(E)}}const Zt=E.texture;(Zt.isData3DTexture||Zt.isDataArrayTexture||Zt.isCompressedArrayTexture)&&(Vt=!0);const Kt=S.get(E).__webglFramebuffer;E.isWebGLCubeRenderTarget?(Array.isArray(Kt[X])?rt=Kt[X][it]:rt=Kt[X],st=!0):E.samples>0&&z.useMultisampledRTT(E)===!1?rt=S.get(E).__webglMultisampledFramebuffer:Array.isArray(Kt)?rt=Kt[it]:rt=Kt,I.copy(E.viewport),U.copy(E.scissor),W=E.scissorTest}else I.copy(ot).multiplyScalar(Ct).floor(),U.copy(pt).multiplyScalar(Ct).floor(),W=vt;if(it!==0&&(rt=te),B.bindFramebuffer(R.FRAMEBUFFER,rt)&&B.drawBuffers(E,rt),B.viewport(I),B.scissor(U),B.setScissorTest(W),st){const Ht=S.get(E.texture);R.framebufferTexture2D(R.FRAMEBUFFER,R.COLOR_ATTACHMENT0,R.TEXTURE_CUBE_MAP_POSITIVE_X+X,Ht.__webglTexture,it)}else if(Vt){const Ht=X;for(let Zt=0;Zt<E.textures.length;Zt++){const Kt=S.get(E.textures[Zt]);R.framebufferTextureLayer(R.FRAMEBUFFER,R.COLOR_ATTACHMENT0+Zt,Kt.__webglTexture,it,Ht)}}else if(E!==null&&it!==0){const Ht=S.get(E.texture);R.framebufferTexture2D(R.FRAMEBUFFER,R.COLOR_ATTACHMENT0,R.TEXTURE_2D,Ht.__webglTexture,it)}V=-1},this.readRenderTargetPixels=function(E,X,it,rt,st,Vt,qt,Ht=0){if(!(E&&E.isWebGLRenderTarget)){Me("WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");return}let Zt=S.get(E).__webglFramebuffer;if(E.isWebGLCubeRenderTarget&&qt!==void 0&&(Zt=Zt[qt]),Zt){B.bindFramebuffer(R.FRAMEBUFFER,Zt);try{const Kt=E.textures[Ht],he=Kt.format,fe=Kt.type;if(E.textures.length>1&&R.readBuffer(R.COLOR_ATTACHMENT0+Ht),!$.textureFormatReadable(he)){Me("WebGLRenderer.readRenderTargetPixels: renderTarget is not in RGBA or implementation defined format.");return}if(!$.textureTypeReadable(fe)){Me("WebGLRenderer.readRenderTargetPixels: renderTarget is not in UnsignedByteType or implementation defined type.");return}X>=0&&X<=E.width-rt&&it>=0&&it<=E.height-st&&R.readPixels(X,it,rt,st,Pt.convert(he),Pt.convert(fe),Vt)}finally{const Kt=k!==null?S.get(k).__webglFramebuffer:null;B.bindFramebuffer(R.FRAMEBUFFER,Kt)}}},this.readRenderTargetPixelsAsync=async function(E,X,it,rt,st,Vt,qt,Ht=0){if(!(E&&E.isWebGLRenderTarget))throw new Error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");let Zt=S.get(E).__webglFramebuffer;if(E.isWebGLCubeRenderTarget&&qt!==void 0&&(Zt=Zt[qt]),Zt)if(X>=0&&X<=E.width-rt&&it>=0&&it<=E.height-st){B.bindFramebuffer(R.FRAMEBUFFER,Zt);const Kt=E.textures[Ht],he=Kt.format,fe=Kt.type;if(E.textures.length>1&&R.readBuffer(R.COLOR_ATTACHMENT0+Ht),!$.textureFormatReadable(he))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in RGBA or implementation defined format.");if(!$.textureTypeReadable(fe))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in UnsignedByteType or implementation defined type.");const ie=R.createBuffer();R.bindBuffer(R.PIXEL_PACK_BUFFER,ie),R.bufferData(R.PIXEL_PACK_BUFFER,Vt.byteLength,R.STREAM_READ),R.readPixels(X,it,rt,st,Pt.convert(he),Pt.convert(fe),0);const Te=k!==null?S.get(k).__webglFramebuffer:null;B.bindFramebuffer(R.FRAMEBUFFER,Te);const Ge=R.fenceSync(R.SYNC_GPU_COMMANDS_COMPLETE,0);return R.flush(),await Nu(R,Ge,4),R.bindBuffer(R.PIXEL_PACK_BUFFER,ie),R.getBufferSubData(R.PIXEL_PACK_BUFFER,0,Vt),R.deleteBuffer(ie),R.deleteSync(Ge),Vt}else throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: requested read bounds are out of range.")},this.copyFramebufferToTexture=function(E,X=null,it=0){const rt=Math.pow(2,-it),st=Math.floor(E.image.width*rt),Vt=Math.floor(E.image.height*rt),qt=X!==null?X.x:0,Ht=X!==null?X.y:0;z.setTexture2D(E,0),R.copyTexSubImage2D(R.TEXTURE_2D,it,0,0,qt,Ht,st,Vt),B.unbindTexture()};const re=R.createFramebuffer(),ee=R.createFramebuffer();this.copyTextureToTexture=function(E,X,it=null,rt=null,st=0,Vt=0){let qt,Ht,Zt,Kt,he,fe,ie,Te,Ge;const ze=E.isCompressedTexture?E.mipmaps[Vt]:E.image;if(it!==null)qt=it.max.x-it.min.x,Ht=it.max.y-it.min.y,Zt=it.isBox3?it.max.z-it.min.z:1,Kt=it.min.x,he=it.min.y,fe=it.isBox3?it.min.z:0;else{const sn=Math.pow(2,-st);qt=Math.floor(ze.width*sn),Ht=Math.floor(ze.height*sn),E.isDataArrayTexture?Zt=ze.depth:E.isData3DTexture?Zt=Math.floor(ze.depth*sn):Zt=1,Kt=0,he=0,fe=0}rt!==null?(ie=rt.x,Te=rt.y,Ge=rt.z):(ie=0,Te=0,Ge=0);const Ae=Pt.convert(X.format),an=Pt.convert(X.type);let ne;X.isData3DTexture?(z.setTexture3D(X,0),ne=R.TEXTURE_3D):X.isDataArrayTexture||X.isCompressedArrayTexture?(z.setTexture2DArray(X,0),ne=R.TEXTURE_2D_ARRAY):(z.setTexture2D(X,0),ne=R.TEXTURE_2D),R.pixelStorei(R.UNPACK_FLIP_Y_WEBGL,X.flipY),R.pixelStorei(R.UNPACK_PREMULTIPLY_ALPHA_WEBGL,X.premultiplyAlpha),R.pixelStorei(R.UNPACK_ALIGNMENT,X.unpackAlignment);const Tn=R.getParameter(R.UNPACK_ROW_LENGTH),be=R.getParameter(R.UNPACK_IMAGE_HEIGHT),Bn=R.getParameter(R.UNPACK_SKIP_PIXELS),qn=R.getParameter(R.UNPACK_SKIP_ROWS),Bi=R.getParameter(R.UNPACK_SKIP_IMAGES);R.pixelStorei(R.UNPACK_ROW_LENGTH,ze.width),R.pixelStorei(R.UNPACK_IMAGE_HEIGHT,ze.height),R.pixelStorei(R.UNPACK_SKIP_PIXELS,Kt),R.pixelStorei(R.UNPACK_SKIP_ROWS,he),R.pixelStorei(R.UNPACK_SKIP_IMAGES,fe);const as=E.isDataArrayTexture||E.isData3DTexture,Pe=X.isDataArrayTexture||X.isData3DTexture;if(E.isDepthTexture){const sn=S.get(E),yi=S.get(X),Qe=S.get(sn.__renderTarget),Si=S.get(yi.__renderTarget);B.bindFramebuffer(R.READ_FRAMEBUFFER,Qe.__webglFramebuffer),B.bindFramebuffer(R.DRAW_FRAMEBUFFER,Si.__webglFramebuffer);for(let ls=0;ls<Zt;ls++)as&&(R.framebufferTextureLayer(R.READ_FRAMEBUFFER,R.COLOR_ATTACHMENT0,S.get(E).__webglTexture,st,fe+ls),R.framebufferTextureLayer(R.DRAW_FRAMEBUFFER,R.COLOR_ATTACHMENT0,S.get(X).__webglTexture,Vt,Ge+ls)),R.blitFramebuffer(Kt,he,qt,Ht,ie,Te,qt,Ht,R.DEPTH_BUFFER_BIT,R.NEAREST);B.bindFramebuffer(R.READ_FRAMEBUFFER,null),B.bindFramebuffer(R.DRAW_FRAMEBUFFER,null)}else if(st!==0||E.isRenderTargetTexture||S.has(E)){const sn=S.get(E),yi=S.get(X);B.bindFramebuffer(R.READ_FRAMEBUFFER,re),B.bindFramebuffer(R.DRAW_FRAMEBUFFER,ee);for(let Qe=0;Qe<Zt;Qe++)as?R.framebufferTextureLayer(R.READ_FRAMEBUFFER,R.COLOR_ATTACHMENT0,sn.__webglTexture,st,fe+Qe):R.framebufferTexture2D(R.READ_FRAMEBUFFER,R.COLOR_ATTACHMENT0,R.TEXTURE_2D,sn.__webglTexture,st),Pe?R.framebufferTextureLayer(R.DRAW_FRAMEBUFFER,R.COLOR_ATTACHMENT0,yi.__webglTexture,Vt,Ge+Qe):R.framebufferTexture2D(R.DRAW_FRAMEBUFFER,R.COLOR_ATTACHMENT0,R.TEXTURE_2D,yi.__webglTexture,Vt),st!==0?R.blitFramebuffer(Kt,he,qt,Ht,ie,Te,qt,Ht,R.COLOR_BUFFER_BIT,R.NEAREST):Pe?R.copyTexSubImage3D(ne,Vt,ie,Te,Ge+Qe,Kt,he,qt,Ht):R.copyTexSubImage2D(ne,Vt,ie,Te,Kt,he,qt,Ht);B.bindFramebuffer(R.READ_FRAMEBUFFER,null),B.bindFramebuffer(R.DRAW_FRAMEBUFFER,null)}else Pe?E.isDataTexture||E.isData3DTexture?R.texSubImage3D(ne,Vt,ie,Te,Ge,qt,Ht,Zt,Ae,an,ze.data):X.isCompressedArrayTexture?R.compressedTexSubImage3D(ne,Vt,ie,Te,Ge,qt,Ht,Zt,Ae,ze.data):R.texSubImage3D(ne,Vt,ie,Te,Ge,qt,Ht,Zt,Ae,an,ze):E.isDataTexture?R.texSubImage2D(R.TEXTURE_2D,Vt,ie,Te,qt,Ht,Ae,an,ze.data):E.isCompressedTexture?R.compressedTexSubImage2D(R.TEXTURE_2D,Vt,ie,Te,ze.width,ze.height,Ae,ze.data):R.texSubImage2D(R.TEXTURE_2D,Vt,ie,Te,qt,Ht,Ae,an,ze);R.pixelStorei(R.UNPACK_ROW_LENGTH,Tn),R.pixelStorei(R.UNPACK_IMAGE_HEIGHT,be),R.pixelStorei(R.UNPACK_SKIP_PIXELS,Bn),R.pixelStorei(R.UNPACK_SKIP_ROWS,qn),R.pixelStorei(R.UNPACK_SKIP_IMAGES,Bi),Vt===0&&X.generateMipmaps&&R.generateMipmap(ne),B.unbindTexture()},this.initRenderTarget=function(E){S.get(E).__webglFramebuffer===void 0&&z.setupRenderTarget(E)},this.initTexture=function(E){E.isCubeTexture?z.setTextureCube(E,0):E.isData3DTexture?z.setTexture3D(E,0):E.isDataArrayTexture||E.isCompressedArrayTexture?z.setTexture2DArray(E,0):z.setTexture2D(E,0),B.unbindTexture()},this.resetState=function(){P=0,D=0,k=null,B.reset(),Et.reset()},typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}get coordinateSystem(){return $n}get outputColorSpace(){return this._outputColorSpace}set outputColorSpace(t){this._outputColorSpace=t;const e=this.getContext();e.drawingBufferColorSpace=ye._getDrawingBufferColorSpace(t),e.unpackColorSpace=ye._getUnpackColorSpace()}}const Ec={type:"change"},rl={type:"start"},Bh={type:"end"},ho=new Vo,Tc=new Pi,u3=Math.cos(70*ve.DEG2RAD),je=new O,Mn=2*Math.PI,Re={NONE:-1,ROTATE:0,DOLLY:1,PAN:2,TOUCH_ROTATE:3,TOUCH_PAN:4,TOUCH_DOLLY_PAN:5,TOUCH_DOLLY_ROTATE:6},Pa=1e-6;class f3 extends g1{constructor(t,e=null){super(t,e),this.state=Re.NONE,this.target=new O,this.cursor=new O,this.minDistance=0,this.maxDistance=1/0,this.minZoom=0,this.maxZoom=1/0,this.minTargetRadius=0,this.maxTargetRadius=1/0,this.minPolarAngle=0,this.maxPolarAngle=Math.PI,this.minAzimuthAngle=-1/0,this.maxAzimuthAngle=1/0,this.enableDamping=!1,this.dampingFactor=.05,this.enableZoom=!0,this.zoomSpeed=1,this.enableRotate=!0,this.rotateSpeed=1,this.keyRotateSpeed=1,this.enablePan=!0,this.panSpeed=1,this.screenSpacePanning=!0,this.keyPanSpeed=7,this.zoomToCursor=!1,this.autoRotate=!1,this.autoRotateSpeed=2,this.keys={LEFT:"ArrowLeft",UP:"ArrowUp",RIGHT:"ArrowRight",BOTTOM:"ArrowDown"},this.mouseButtons={LEFT:gi.ROTATE,MIDDLE:gi.DOLLY,RIGHT:gi.PAN},this.touches={ONE:Li.ROTATE,TWO:Li.DOLLY_PAN},this.target0=this.target.clone(),this.position0=this.object.position.clone(),this.zoom0=this.object.zoom,this._cursorStyle="auto",this._domElementKeyEvents=null,this._lastPosition=new O,this._lastQuaternion=new zn,this._lastTargetPosition=new O,this._quat=new zn().setFromUnitVectors(t.up,new O(0,1,0)),this._quatInverse=this._quat.clone().invert(),this._spherical=new tc,this._sphericalDelta=new tc,this._scale=1,this._panOffset=new O,this._rotateStart=new Tt,this._rotateEnd=new Tt,this._rotateDelta=new Tt,this._panStart=new Tt,this._panEnd=new Tt,this._panDelta=new Tt,this._dollyStart=new Tt,this._dollyEnd=new Tt,this._dollyDelta=new Tt,this._dollyDirection=new O,this._mouse=new Tt,this._performCursorZoom=!1,this._pointers=[],this._pointerPositions={},this._controlActive=!1,this._onPointerMove=p3.bind(this),this._onPointerDown=d3.bind(this),this._onPointerUp=m3.bind(this),this._onContextMenu=S3.bind(this),this._onMouseWheel=_3.bind(this),this._onKeyDown=v3.bind(this),this._onTouchStart=M3.bind(this),this._onTouchMove=y3.bind(this),this._onMouseDown=g3.bind(this),this._onMouseMove=x3.bind(this),this._interceptControlDown=b3.bind(this),this._interceptControlUp=w3.bind(this),this.domElement!==null&&this.connect(this.domElement),this.update()}set cursorStyle(t){this._cursorStyle=t,t==="grab"?this.domElement.style.cursor="grab":this.domElement.style.cursor="auto"}get cursorStyle(){return this._cursorStyle}connect(t){super.connect(t),this.domElement.addEventListener("pointerdown",this._onPointerDown),this.domElement.addEventListener("pointercancel",this._onPointerUp),this.domElement.addEventListener("contextmenu",this._onContextMenu),this.domElement.addEventListener("wheel",this._onMouseWheel,{passive:!1}),this.domElement.getRootNode().addEventListener("keydown",this._interceptControlDown,{passive:!0,capture:!0}),this.domElement.style.touchAction="none"}disconnect(){this.domElement.removeEventListener("pointerdown",this._onPointerDown),this.domElement.ownerDocument.removeEventListener("pointermove",this._onPointerMove),this.domElement.ownerDocument.removeEventListener("pointerup",this._onPointerUp),this.domElement.removeEventListener("pointercancel",this._onPointerUp),this.domElement.removeEventListener("wheel",this._onMouseWheel),this.domElement.removeEventListener("contextmenu",this._onContextMenu),this.stopListenToKeyEvents(),this.domElement.getRootNode().removeEventListener("keydown",this._interceptControlDown,{capture:!0}),this.domElement.style.touchAction="auto"}dispose(){this.disconnect()}getPolarAngle(){return this._spherical.phi}getAzimuthalAngle(){return this._spherical.theta}getDistance(){return this.object.position.distanceTo(this.target)}listenToKeyEvents(t){t.addEventListener("keydown",this._onKeyDown),this._domElementKeyEvents=t}stopListenToKeyEvents(){this._domElementKeyEvents!==null&&(this._domElementKeyEvents.removeEventListener("keydown",this._onKeyDown),this._domElementKeyEvents=null)}saveState(){this.target0.copy(this.target),this.position0.copy(this.object.position),this.zoom0=this.object.zoom}reset(){this.target.copy(this.target0),this.object.position.copy(this.position0),this.object.zoom=this.zoom0,this.object.updateProjectionMatrix(),this.dispatchEvent(Ec),this.update(),this.state=Re.NONE}pan(t,e){this._pan(t,e),this.update()}dollyIn(t){this._dollyIn(t),this.update()}dollyOut(t){this._dollyOut(t),this.update()}rotateLeft(t){this._rotateLeft(t),this.update()}rotateUp(t){this._rotateUp(t),this.update()}update(t=null){const e=this.object.position;je.copy(e).sub(this.target),je.applyQuaternion(this._quat),this._spherical.setFromVector3(je),this.autoRotate&&this.state===Re.NONE&&this._rotateLeft(this._getAutoRotationAngle(t)),this.enableDamping?(this._spherical.theta+=this._sphericalDelta.theta*this.dampingFactor,this._spherical.phi+=this._sphericalDelta.phi*this.dampingFactor):(this._spherical.theta+=this._sphericalDelta.theta,this._spherical.phi+=this._sphericalDelta.phi);let n=this.minAzimuthAngle,s=this.maxAzimuthAngle;isFinite(n)&&isFinite(s)&&(n<-Math.PI?n+=Mn:n>Math.PI&&(n-=Mn),s<-Math.PI?s+=Mn:s>Math.PI&&(s-=Mn),n<=s?this._spherical.theta=Math.max(n,Math.min(s,this._spherical.theta)):this._spherical.theta=this._spherical.theta>(n+s)/2?Math.max(n,this._spherical.theta):Math.min(s,this._spherical.theta)),this._spherical.phi=Math.max(this.minPolarAngle,Math.min(this.maxPolarAngle,this._spherical.phi)),this._spherical.makeSafe(),this.enableDamping===!0?this.target.addScaledVector(this._panOffset,this.dampingFactor):this.target.add(this._panOffset),this.target.sub(this.cursor),this.target.clampLength(this.minTargetRadius,this.maxTargetRadius),this.target.add(this.cursor);let r=!1;if(this.zoomToCursor&&this._performCursorZoom||this.object.isOrthographicCamera)this._spherical.radius=this._clampDistance(this._spherical.radius);else{const o=this._spherical.radius;this._spherical.radius=this._clampDistance(this._spherical.radius*this._scale),r=o!=this._spherical.radius}if(je.setFromSpherical(this._spherical),je.applyQuaternion(this._quatInverse),e.copy(this.target).add(je),this.object.lookAt(this.target),this.enableDamping===!0?(this._sphericalDelta.theta*=1-this.dampingFactor,this._sphericalDelta.phi*=1-this.dampingFactor,this._panOffset.multiplyScalar(1-this.dampingFactor)):(this._sphericalDelta.set(0,0,0),this._panOffset.set(0,0,0)),this.zoomToCursor&&this._performCursorZoom){let o=null;if(this.object.isPerspectiveCamera){const a=je.length();o=this._clampDistance(a*this._scale);const l=a-o;this.object.position.addScaledVector(this._dollyDirection,l),this.object.updateMatrixWorld(),r=!!l}else if(this.object.isOrthographicCamera){const a=new O(this._mouse.x,this._mouse.y,0);a.unproject(this.object);const l=this.object.zoom;this.object.zoom=Math.max(this.minZoom,Math.min(this.maxZoom,this.object.zoom/this._scale)),this.object.updateProjectionMatrix(),r=l!==this.object.zoom;const c=new O(this._mouse.x,this._mouse.y,0);c.unproject(this.object),this.object.position.sub(c).add(a),this.object.updateMatrixWorld(),o=je.length()}else console.warn("WARNING: OrbitControls.js encountered an unknown camera type - zoom to cursor disabled."),this.zoomToCursor=!1;o!==null&&(this.screenSpacePanning?this.target.set(0,0,-1).transformDirection(this.object.matrix).multiplyScalar(o).add(this.object.position):(ho.origin.copy(this.object.position),ho.direction.set(0,0,-1).transformDirection(this.object.matrix),Math.abs(this.object.up.dot(ho.direction))<u3?this.object.lookAt(this.target):(Tc.setFromNormalAndCoplanarPoint(this.object.up,this.target),ho.intersectPlane(Tc,this.target))))}else if(this.object.isOrthographicCamera){const o=this.object.zoom;this.object.zoom=Math.max(this.minZoom,Math.min(this.maxZoom,this.object.zoom/this._scale)),o!==this.object.zoom&&(this.object.updateProjectionMatrix(),r=!0)}return this._scale=1,this._performCursorZoom=!1,r||this._lastPosition.distanceToSquared(this.object.position)>Pa||8*(1-this._lastQuaternion.dot(this.object.quaternion))>Pa||this._lastTargetPosition.distanceToSquared(this.target)>Pa?(this.dispatchEvent(Ec),this._lastPosition.copy(this.object.position),this._lastQuaternion.copy(this.object.quaternion),this._lastTargetPosition.copy(this.target),!0):!1}_getAutoRotationAngle(t){return t!==null?Mn/60*this.autoRotateSpeed*t:Mn/60/60*this.autoRotateSpeed}_getZoomScale(t){const e=Math.abs(t*.01);return Math.pow(.95,this.zoomSpeed*e)}_rotateLeft(t){this._sphericalDelta.theta-=t}_rotateUp(t){this._sphericalDelta.phi-=t}_panLeft(t,e){je.setFromMatrixColumn(e,0),je.multiplyScalar(-t),this._panOffset.add(je)}_panUp(t,e){this.screenSpacePanning===!0?je.setFromMatrixColumn(e,1):(je.setFromMatrixColumn(e,0),je.crossVectors(this.object.up,je)),je.multiplyScalar(t),this._panOffset.add(je)}_pan(t,e){const n=this.domElement;if(this.object.isPerspectiveCamera){const s=this.object.position;je.copy(s).sub(this.target);let r=je.length();r*=Math.tan(this.object.fov/2*Math.PI/180),this._panLeft(2*t*r/n.clientHeight,this.object.matrix),this._panUp(2*e*r/n.clientHeight,this.object.matrix)}else this.object.isOrthographicCamera?(this._panLeft(t*(this.object.right-this.object.left)/this.object.zoom/n.clientWidth,this.object.matrix),this._panUp(e*(this.object.top-this.object.bottom)/this.object.zoom/n.clientHeight,this.object.matrix)):(console.warn("WARNING: OrbitControls.js encountered an unknown camera type - pan disabled."),this.enablePan=!1)}_dollyOut(t){this.object.isPerspectiveCamera||this.object.isOrthographicCamera?this._scale/=t:(console.warn("WARNING: OrbitControls.js encountered an unknown camera type - dolly/zoom disabled."),this.enableZoom=!1)}_dollyIn(t){this.object.isPerspectiveCamera||this.object.isOrthographicCamera?this._scale*=t:(console.warn("WARNING: OrbitControls.js encountered an unknown camera type - dolly/zoom disabled."),this.enableZoom=!1)}_updateZoomParameters(t,e){if(!this.zoomToCursor)return;this._performCursorZoom=!0;const n=this.domElement.getBoundingClientRect(),s=t-n.left,r=e-n.top,o=n.width,a=n.height;this._mouse.x=s/o*2-1,this._mouse.y=-(r/a)*2+1,this._dollyDirection.set(this._mouse.x,this._mouse.y,1).unproject(this.object).sub(this.object.position).normalize()}_clampDistance(t){return Math.max(this.minDistance,Math.min(this.maxDistance,t))}_handleMouseDownRotate(t){this._rotateStart.set(t.clientX,t.clientY)}_handleMouseDownDolly(t){this._updateZoomParameters(t.clientX,t.clientX),this._dollyStart.set(t.clientX,t.clientY)}_handleMouseDownPan(t){this._panStart.set(t.clientX,t.clientY)}_handleMouseMoveRotate(t){this._rotateEnd.set(t.clientX,t.clientY),this._rotateDelta.subVectors(this._rotateEnd,this._rotateStart).multiplyScalar(this.rotateSpeed);const e=this.domElement;this._rotateLeft(Mn*this._rotateDelta.x/e.clientHeight),this._rotateUp(Mn*this._rotateDelta.y/e.clientHeight),this._rotateStart.copy(this._rotateEnd),this.update()}_handleMouseMoveDolly(t){this._dollyEnd.set(t.clientX,t.clientY),this._dollyDelta.subVectors(this._dollyEnd,this._dollyStart),this._dollyDelta.y>0?this._dollyOut(this._getZoomScale(this._dollyDelta.y)):this._dollyDelta.y<0&&this._dollyIn(this._getZoomScale(this._dollyDelta.y)),this._dollyStart.copy(this._dollyEnd),this.update()}_handleMouseMovePan(t){this._panEnd.set(t.clientX,t.clientY),this._panDelta.subVectors(this._panEnd,this._panStart).multiplyScalar(this.panSpeed),this._pan(this._panDelta.x,this._panDelta.y),this._panStart.copy(this._panEnd),this.update()}_handleMouseWheel(t){this._updateZoomParameters(t.clientX,t.clientY),t.deltaY<0?this._dollyIn(this._getZoomScale(t.deltaY)):t.deltaY>0&&this._dollyOut(this._getZoomScale(t.deltaY)),this.update()}_handleKeyDown(t){let e=!1;switch(t.code){case this.keys.UP:t.ctrlKey||t.metaKey||t.shiftKey?this.enableRotate&&this._rotateUp(Mn*this.keyRotateSpeed/this.domElement.clientHeight):this.enablePan&&this._pan(0,this.keyPanSpeed),e=!0;break;case this.keys.BOTTOM:t.ctrlKey||t.metaKey||t.shiftKey?this.enableRotate&&this._rotateUp(-Mn*this.keyRotateSpeed/this.domElement.clientHeight):this.enablePan&&this._pan(0,-this.keyPanSpeed),e=!0;break;case this.keys.LEFT:t.ctrlKey||t.metaKey||t.shiftKey?this.enableRotate&&this._rotateLeft(Mn*this.keyRotateSpeed/this.domElement.clientHeight):this.enablePan&&this._pan(this.keyPanSpeed,0),e=!0;break;case this.keys.RIGHT:t.ctrlKey||t.metaKey||t.shiftKey?this.enableRotate&&this._rotateLeft(-Mn*this.keyRotateSpeed/this.domElement.clientHeight):this.enablePan&&this._pan(-this.keyPanSpeed,0),e=!0;break}e&&(t.preventDefault(),this.update())}_handleTouchStartRotate(t){if(this._pointers.length===1)this._rotateStart.set(t.pageX,t.pageY);else{const e=this._getSecondPointerPosition(t),n=.5*(t.pageX+e.x),s=.5*(t.pageY+e.y);this._rotateStart.set(n,s)}}_handleTouchStartPan(t){if(this._pointers.length===1)this._panStart.set(t.pageX,t.pageY);else{const e=this._getSecondPointerPosition(t),n=.5*(t.pageX+e.x),s=.5*(t.pageY+e.y);this._panStart.set(n,s)}}_handleTouchStartDolly(t){const e=this._getSecondPointerPosition(t),n=t.pageX-e.x,s=t.pageY-e.y,r=Math.sqrt(n*n+s*s);this._dollyStart.set(0,r)}_handleTouchStartDollyPan(t){this.enableZoom&&this._handleTouchStartDolly(t),this.enablePan&&this._handleTouchStartPan(t)}_handleTouchStartDollyRotate(t){this.enableZoom&&this._handleTouchStartDolly(t),this.enableRotate&&this._handleTouchStartRotate(t)}_handleTouchMoveRotate(t){if(this._pointers.length==1)this._rotateEnd.set(t.pageX,t.pageY);else{const n=this._getSecondPointerPosition(t),s=.5*(t.pageX+n.x),r=.5*(t.pageY+n.y);this._rotateEnd.set(s,r)}this._rotateDelta.subVectors(this._rotateEnd,this._rotateStart).multiplyScalar(this.rotateSpeed);const e=this.domElement;this._rotateLeft(Mn*this._rotateDelta.x/e.clientHeight),this._rotateUp(Mn*this._rotateDelta.y/e.clientHeight),this._rotateStart.copy(this._rotateEnd)}_handleTouchMovePan(t){if(this._pointers.length===1)this._panEnd.set(t.pageX,t.pageY);else{const e=this._getSecondPointerPosition(t),n=.5*(t.pageX+e.x),s=.5*(t.pageY+e.y);this._panEnd.set(n,s)}this._panDelta.subVectors(this._panEnd,this._panStart).multiplyScalar(this.panSpeed),this._pan(this._panDelta.x,this._panDelta.y),this._panStart.copy(this._panEnd)}_handleTouchMoveDolly(t){const e=this._getSecondPointerPosition(t),n=t.pageX-e.x,s=t.pageY-e.y,r=Math.sqrt(n*n+s*s);this._dollyEnd.set(0,r),this._dollyDelta.set(0,Math.pow(this._dollyEnd.y/this._dollyStart.y,this.zoomSpeed)),this._dollyOut(this._dollyDelta.y),this._dollyStart.copy(this._dollyEnd);const o=(t.pageX+e.x)*.5,a=(t.pageY+e.y)*.5;this._updateZoomParameters(o,a)}_handleTouchMoveDollyPan(t){this.enableZoom&&this._handleTouchMoveDolly(t),this.enablePan&&this._handleTouchMovePan(t)}_handleTouchMoveDollyRotate(t){this.enableZoom&&this._handleTouchMoveDolly(t),this.enableRotate&&this._handleTouchMoveRotate(t)}_addPointer(t){this._pointers.push(t.pointerId)}_removePointer(t){delete this._pointerPositions[t.pointerId];for(let e=0;e<this._pointers.length;e++)if(this._pointers[e]==t.pointerId){this._pointers.splice(e,1);return}}_isTrackingPointer(t){for(let e=0;e<this._pointers.length;e++)if(this._pointers[e]==t.pointerId)return!0;return!1}_trackPointer(t){let e=this._pointerPositions[t.pointerId];e===void 0&&(e=new Tt,this._pointerPositions[t.pointerId]=e),e.set(t.pageX,t.pageY)}_getSecondPointerPosition(t){const e=t.pointerId===this._pointers[0]?this._pointers[1]:this._pointers[0];return this._pointerPositions[e]}_customWheelEvent(t){const e=t.deltaMode,n={clientX:t.clientX,clientY:t.clientY,deltaY:t.deltaY};switch(e){case 1:n.deltaY*=16;break;case 2:n.deltaY*=100;break}return t.ctrlKey&&!this._controlActive&&(n.deltaY*=10),n}}function d3(i){this.enabled!==!1&&(this._pointers.length===0&&(this.domElement.setPointerCapture(i.pointerId),this.domElement.ownerDocument.addEventListener("pointermove",this._onPointerMove),this.domElement.ownerDocument.addEventListener("pointerup",this._onPointerUp)),!this._isTrackingPointer(i)&&(this._addPointer(i),i.pointerType==="touch"?this._onTouchStart(i):this._onMouseDown(i),this._cursorStyle==="grab"&&(this.domElement.style.cursor="grabbing")))}function p3(i){this.enabled!==!1&&(i.pointerType==="touch"?this._onTouchMove(i):this._onMouseMove(i))}function m3(i){switch(this._removePointer(i),this._pointers.length){case 0:this.domElement.releasePointerCapture(i.pointerId),this.domElement.ownerDocument.removeEventListener("pointermove",this._onPointerMove),this.domElement.ownerDocument.removeEventListener("pointerup",this._onPointerUp),this.dispatchEvent(Bh),this.state=Re.NONE,this._cursorStyle==="grab"&&(this.domElement.style.cursor="grab");break;case 1:const t=this._pointers[0],e=this._pointerPositions[t];this._onTouchStart({pointerId:t,pageX:e.x,pageY:e.y});break}}function g3(i){let t;switch(i.button){case 0:t=this.mouseButtons.LEFT;break;case 1:t=this.mouseButtons.MIDDLE;break;case 2:t=this.mouseButtons.RIGHT;break;default:t=-1}switch(t){case gi.DOLLY:if(this.enableZoom===!1)return;this._handleMouseDownDolly(i),this.state=Re.DOLLY;break;case gi.ROTATE:if(i.ctrlKey||i.metaKey||i.shiftKey){if(this.enablePan===!1)return;this._handleMouseDownPan(i),this.state=Re.PAN}else{if(this.enableRotate===!1)return;this._handleMouseDownRotate(i),this.state=Re.ROTATE}break;case gi.PAN:if(i.ctrlKey||i.metaKey||i.shiftKey){if(this.enableRotate===!1)return;this._handleMouseDownRotate(i),this.state=Re.ROTATE}else{if(this.enablePan===!1)return;this._handleMouseDownPan(i),this.state=Re.PAN}break;default:this.state=Re.NONE}this.state!==Re.NONE&&this.dispatchEvent(rl)}function x3(i){switch(this.state){case Re.ROTATE:if(this.enableRotate===!1)return;this._handleMouseMoveRotate(i);break;case Re.DOLLY:if(this.enableZoom===!1)return;this._handleMouseMoveDolly(i);break;case Re.PAN:if(this.enablePan===!1)return;this._handleMouseMovePan(i);break}}function _3(i){this.enabled===!1||this.enableZoom===!1||this.state!==Re.NONE||(i.preventDefault(),this.dispatchEvent(rl),this._handleMouseWheel(this._customWheelEvent(i)),this.dispatchEvent(Bh))}function v3(i){this.enabled!==!1&&this._handleKeyDown(i)}function M3(i){switch(this._trackPointer(i),this._pointers.length){case 1:switch(this.touches.ONE){case Li.ROTATE:if(this.enableRotate===!1)return;this._handleTouchStartRotate(i),this.state=Re.TOUCH_ROTATE;break;case Li.PAN:if(this.enablePan===!1)return;this._handleTouchStartPan(i),this.state=Re.TOUCH_PAN;break;default:this.state=Re.NONE}break;case 2:switch(this.touches.TWO){case Li.DOLLY_PAN:if(this.enableZoom===!1&&this.enablePan===!1)return;this._handleTouchStartDollyPan(i),this.state=Re.TOUCH_DOLLY_PAN;break;case Li.DOLLY_ROTATE:if(this.enableZoom===!1&&this.enableRotate===!1)return;this._handleTouchStartDollyRotate(i),this.state=Re.TOUCH_DOLLY_ROTATE;break;default:this.state=Re.NONE}break;default:this.state=Re.NONE}this.state!==Re.NONE&&this.dispatchEvent(rl)}function y3(i){switch(this._trackPointer(i),this.state){case Re.TOUCH_ROTATE:if(this.enableRotate===!1)return;this._handleTouchMoveRotate(i),this.update();break;case Re.TOUCH_PAN:if(this.enablePan===!1)return;this._handleTouchMovePan(i),this.update();break;case Re.TOUCH_DOLLY_PAN:if(this.enableZoom===!1&&this.enablePan===!1)return;this._handleTouchMoveDollyPan(i),this.update();break;case Re.TOUCH_DOLLY_ROTATE:if(this.enableZoom===!1&&this.enableRotate===!1)return;this._handleTouchMoveDollyRotate(i),this.update();break;default:this.state=Re.NONE}}function S3(i){this.enabled!==!1&&i.preventDefault()}function b3(i){i.key==="Control"&&(this._controlActive=!0,this.domElement.getRootNode().addEventListener("keyup",this._interceptControlUp,{passive:!0,capture:!0}))}function w3(i){i.key==="Control"&&(this._controlActive=!1,this.domElement.getRootNode().removeEventListener("keyup",this._interceptControlUp,{passive:!0,capture:!0}))}function Hn(i,t,e=.12){const n=t.clone().sub(i),s=new nn(e,n.length(),e);return s.applyQuaternion(new zn().setFromUnitVectors(new O(0,1,0),n.normalize())),s.translate((i.x+t.x)/2,(i.y+t.y)/2,(i.z+t.z)/2),s}function E3(i,t,e,n,s,r){const o=[],a=[],l=[],c=(x,p,m)=>new O(i+n*x-s*m,e+p,t+s*x+n*m);for(const x of[-1.35,1.35])for(const p of[-1.35,1.35])o.push(Hn(c(x,0,p),c(x,20,p),.3));for(let x=1;x<19;x+=3.2)for(const p of[-1,1])o.push(Hn(c(p*1.35,x,-1.35),c(p*1.35,x,1.35),.16)),o.push(Hn(c(-1.35,x,p*1.35),c(1.35,x,p*1.35),.16)),a.push(Hn(c(p*1.35,x,-1.35),c(p*1.35,x+3.2,1.35),.11)),a.push(Hn(c(-1.35,x,p*1.35),c(1.35,x+3.2,p*1.35),.11));const h=new O(i,e+22,t),f=new O(i+s*31*r,e+37,t-n*31*r),u=new O(n,0,s);for(const x of[-1,1])o.push(Hn(h.clone().addScaledVector(u,x*.65),f.clone().addScaledVector(u,x*.65),.18));for(let x=0;x<10;x++){const p=h.clone().lerp(f,x/10),m=h.clone().lerp(f,(x+1)/10);o.push(Hn(p.clone().addScaledVector(u,-.65),m.clone().addScaledVector(u,.65),.11)),a.push(Hn(p.clone().addScaledVector(u,.65),m.clone().addScaledVector(u,-.65),.07))}const d=c(0,28,0);a.push(Hn(d,f,.07),Hn(d,c(0,21,5*r),.08));for(const x of[-1,1])a.push(Hn(f.clone().addScaledVector(u,x*.28),new O(f.x+n*x*.28,e+8,f.z+s*x*.28),.055));const g=new nn(4.65,1.5,3.65);return g.rotateY(Math.atan2(n,s)),g.translate(i,e+21.4,t),l.push(g),{painted:o,steel:a,glass:l}}function T3(i){const t=i.attributes.uv,e=[],{width:n,height:s,depth:r}=i.parameters;for(let o=0;o<t.count;o++){const a=Math.floor(o/4);e.push(t.getX(o)*(a<2?r:n),t.getY(o)*(a===2||a===3?r:s),a===2||a===3?0:1)}return i.setAttribute("cargoCoord",new $t(e,3)),i}function A3(){const i=new Gt({vertexColors:!0,roughness:.74,metalness:.16});return i.onBeforeCompile=t=>{t.vertexShader=`attribute vec3 cargoCoord;varying vec3 cargoUV;
`+t.vertexShader,t.vertexShader=t.vertexShader.replace("#include <begin_vertex>",`#include <begin_vertex>
cargoUV=cargoCoord;`),t.fragmentShader=`varying vec3 cargoUV;
`+t.fragmentShader,t.fragmentShader=t.fragmentShader.replace("#include <color_fragment>",`#include <color_fragment>
   float ribFilter=1.-smoothstep(.11,.34,fwidth(cargoUV.x));
   float ribs=sin(cargoUV.x*17.4533)*ribFilter*cargoUV.z;
   float panel=sin(cargoUV.x*2.7)*.025;
   float baseOcclusion=mix(.65,1.,smoothstep(0.,.45,cargoUV.y));
   diffuseColor.rgb*=baseOcclusion*(.94+ribs*.14+panel);
  `)},i.customProgramCacheKey=()=>"port-corrugated-steel-v1",i}function Ac(i,t,e,n,s){const r=new Un(n,s);return r.setAttribute("contactUV",r.attributes.uv.clone()),r.rotateX(-Math.PI/2),r.translate(i,e,t),r}function C3(){const i=new Bs({color:2108204,transparent:!0,opacity:.32,depthWrite:!1,polygonOffset:!0,polygonOffsetFactor:-2,polygonOffsetUnits:-2});return i.onBeforeCompile=t=>{t.vertexShader=`attribute vec2 contactUV;varying vec2 portUV;
`+t.vertexShader,t.vertexShader=t.vertexShader.replace("#include <begin_vertex>",`#include <begin_vertex>
portUV=contactUV;`),t.fragmentShader=`varying vec2 portUV;
`+t.fragmentShader,t.fragmentShader=t.fragmentShader.replace("#include <color_fragment>",`#include <color_fragment>
float edge=max(abs(portUV.x-.5),abs(portUV.y-.5));diffuseColor.a*=1.-smoothstep(.32,.5,edge);`)},i.customProgramCacheKey=()=>"port-contact-v1",i}function R3(){const i=[[-48,.1],[-45,3],[-39,6.2],[-29,7.8],[-10,8.2],[14,8.2],[32,7.9],[40,6.3],[44,5.4]],t=[[-.12,0],[-.58,.45],[-.88,1.7],[-1,3.8],[-1,5.5],[1,5.5],[1,3.8],[.88,1.7],[.58,.45],[.12,0]],e=[],n=[];for(const[o,a]of i)for(const[l,c]of t){const h=o<-29?(1-c/5.5)*Math.min(6,(-o-29)/3):0;e.push(l*a,c,o+h)}const s=t.length;for(let o=0;o<i.length-1;o++)for(let a=0;a<s;a++){const l=(a+1)%s,c=o*s+a,h=o*s+l,f=(o+1)*s+a,u=(o+1)*s+l;n.push(c,f,h,h,f,u)}for(const o of[0,i.length-1])for(let a=1;a<s-1;a++){const l=o*s,c=l+a,h=l+a+1;o===0?n.push(l,c,h):n.push(l,h,c)}const r=new _e;return r.setAttribute("position",new $t(e,3)),r.setIndex(n),r.computeVertexNormals(),r}const sr=new O;function Fn(i,t,e,n,s,r){const o=2*Math.PI*s/4,a=Math.max(r-2*s,0),l=Math.PI/4;sr.copy(t),sr[n]=0,sr.normalize();const c=.5*o/(o+a),h=1-sr.angleTo(i)/l;return Math.sign(sr[e])===1?h*c:a/(o+a)+c+c*(1-h)}class Ls extends nn{constructor(t=1,e=1,n=1,s=2,r=.1){const o=s*2+1;if(r=Math.min(t/2,e/2,n/2,r),super(1,1,1,o,o,o),this.type="RoundedBoxGeometry",this.parameters={width:t,height:e,depth:n,segments:s,radius:r},o===1)return;const a=this.toNonIndexed();this.index=null,this.attributes.position=a.attributes.position,this.attributes.normal=a.attributes.normal,this.attributes.uv=a.attributes.uv;const l=new O,c=new O,h=new O(t,e,n).divideScalar(2).subScalar(r),f=this.attributes.position.array,u=this.attributes.normal.array,d=this.attributes.uv.array,g=f.length/6,x=new O,p=.5/o;for(let m=0,_=0;m<f.length;m+=3,_+=2)switch(l.fromArray(f,m),c.copy(l),c.x-=Math.sign(c.x)*p,c.y-=Math.sign(c.y)*p,c.z-=Math.sign(c.z)*p,c.normalize(),f[m+0]=h.x*Math.sign(l.x)+c.x*r,f[m+1]=h.y*Math.sign(l.y)+c.y*r,f[m+2]=h.z*Math.sign(l.z)+c.z*r,u[m+0]=c.x,u[m+1]=c.y,u[m+2]=c.z,Math.floor(m/g)){case 0:x.set(1,0,0),d[_+0]=Fn(x,c,"z","y",r,n),d[_+1]=1-Fn(x,c,"y","z",r,e);break;case 1:x.set(-1,0,0),d[_+0]=1-Fn(x,c,"z","y",r,n),d[_+1]=1-Fn(x,c,"y","z",r,e);break;case 2:x.set(0,1,0),d[_+0]=1-Fn(x,c,"x","z",r,t),d[_+1]=Fn(x,c,"z","x",r,n);break;case 3:x.set(0,-1,0),d[_+0]=1-Fn(x,c,"x","z",r,t),d[_+1]=1-Fn(x,c,"z","x",r,n);break;case 4:x.set(0,0,1),d[_+0]=1-Fn(x,c,"x","y",r,t),d[_+1]=1-Fn(x,c,"y","x",r,e);break;case 5:x.set(0,0,-1),d[_+0]=Fn(x,c,"x","y",r,t),d[_+1]=1-Fn(x,c,"y","x",r,e);break}}static fromJSON(t){return new Ls(t.width,t.height,t.depth,t.segments,t.radius)}}const P3=/^(residential|living_street|unclassified|tertiary|secondary|primary|service|road)$/,D3=/^(footway|pedestrian|path|living_street|residential|tertiary|unclassified)$/;function ii(i,t,e){let n=!1;for(let s=0,r=e.length-2;s<e.length;r=s,s+=2)e[s+1]>t!=e[r+1]>t&&i<(e[r]-e[s])*(t-e[s+1])/(e[r+1]-e[s+1])+e[s]&&(n=!n);return n}function Xo(i){const t=new Map;for(const e of i){const n=e[0];let s=1/0,r=1/0,o=-1/0,a=-1/0;for(let l=0;l<n.length;l+=2)s=Math.min(s,n[l]),o=Math.max(o,n[l]),r=Math.min(r,n[l+1]),a=Math.max(a,n[l+1]);for(let l=Math.floor(s/40);l<=Math.floor(o/40);l++)for(let c=Math.floor(r/40);c<=Math.floor(a/40);c++){const h=l+","+c;t.has(h)||t.set(h,[]),t.get(h).push(e)}}return t}function L3(i,t=[],e=Xo(t)){const n=[];for(const[s,r,o]of i)if(!(!s||s.length<4))for(const a of[!1,!0]){if(a?!D3.test(o):!P3.test(o)||r<5)continue;const l=[];let c=0;for(let f=0;f<s.length;f+=2){if(!Number.isFinite(s[f]+s[f+1]))continue;const u=new O(s[f],0,s[f+1]);l.length&&(c+=u.distanceTo(l.at(-1))),l.push(u)}if(l.length<2||c<(a?12:45))continue;const h=new Mh(l,!1,"centripetal");for(const f of[1,-1]){const u=a?/foot|pedestrian|path/.test(o)?r*.18:r*.5+.65:r*.23,d={curve:h,length:c,person:a,direction:f,offset:u,width:r,kind:o},g=Math.ceil(c/1.5);let x=0,p=-1,m=0;for(let _=0;_<=g+1;_++){let M=_<=g;if(M){const y=ur(d,_/g);for(const[T]of e.get(Math.floor(y.x/40)+","+Math.floor(y.z/40))||[])if(ii(y.x,y.z,T)||!a&&[1,-1].some(A=>ii(y.x+Math.cos(y.heading)*.9*A,y.z-Math.sin(y.heading)*.9*A,T))){M=!1;break}}M||(_-1-m>p-x&&(x=m,p=_-1),m=_+1)}if(p>x){const _=(x+1)/g,M=(p-1)/g;(M-_)*c>=(a?12:45)&&(d.start=f===1?_:1-M,d.end=f===1?M:1-_,d.length=c*(M-_),n.push(d))}}}return n}function ur(i,t){const e=i.direction===1?t:1-t,n=(i.start||0)+e*((i.end??1)-(i.start||0)),s=i.curve.getPointAt(n),r=i.curve.getTangentAt(n).multiplyScalar(i.direction);return{x:s.x-r.z*i.offset,z:s.z+r.x*i.offset,heading:Math.atan2(r.x,r.z)}}function kh(i,t,{surfaceOffset:e=.14}={}){const n=new We;n.name="surveyed-street-life",i.add(n);const s=new Map;let r=[],o=new O(1/0,0,0);const a=new Ne,l=[],c=(W,K=.7)=>new Gt({color:W,roughness:K});function h(W,K,j=36){const ut=new On(W,K,j);return ut.count=0,ut.instanceMatrix.setUsage(Lu),ut.castShadow=!1,ut.receiveShadow=!0,n.add(ut),l.push(ut),ut}const f=new nn(1,1,1),u=new Ws(1,10,7),d=new Go(.075,.36,3,6),g=h(new Ls(1,1,1,2,.14),c(16777215)),x=h(new Ws(1,12,8),c(2506568,.22)),p=h(new en(1,1,1,12),c(2238248),144),m=h(f,c(9015436),216),_=h(new Ls(1,1,1,1,.12),c(7759443),36),M=h(new Lo(1,16),new Bs({color:15517836,transparent:!0,opacity:.08,depthWrite:!1,side:Fe}),36),y=h(u,c(2436403),72),T=h(f,c(14866599),72),A=h(u,c(3158061)),C=h(u,c(3423818)),v=h(new Ls(1,1,1,2,.1),c(12370618)),b=h(f,c(9846326),72),F=h(u,c(12817010)),P=h(u,c(16777215)),D=h(d,c(3423818),144),k=h(d,c(11639684),144),V=h(new Lo(1,16),new Bs({color:2371894,transparent:!0,opacity:.36,depthWrite:!1,side:Fe,polygonOffset:!0,polygonOffsetFactor:-2,polygonOffsetUnits:-2}),108);V.castShadow=!1,V.name="moving-contact-shadows",y.name="walking-shoes",p.name="moving-wheels",D.name="walking-leg-segments",k.name="walking-arm-segments",V.material.onBeforeCompile=W=>{W.vertexShader=`varying vec2 contactUV;
`+W.vertexShader,W.vertexShader=W.vertexShader.replace("#include <begin_vertex>",`#include <begin_vertex>
contactUV=uv;`),W.fragmentShader=`varying vec2 contactUV;
`+W.fragmentShader,W.fragmentShader=W.fragmentShader.replace("#include <color_fragment>",`#include <color_fragment>
diffuseColor.a*=1.-smoothstep(.12,.5,length(contactUV-vec2(.5)));`)},V.material.customProgramCacheKey=()=>"soft-moving-contact-v1";function N(W,K,j,ut,xt,Ct,Lt,Yt=0,ot=0,pt=0){W.count>=W.instanceMatrix.count||(a.position.set(K,j,ut),a.scale.set(xt,Ct,Lt),a.rotation.set(Yt,ot,pt),a.updateMatrix(),W.setMatrixAt(W.count++,a.matrix))}function I(W,K,j,ut,xt,Ct){if(V.count>=V.instanceMatrix.count)return;const Lt=new O(t(W-.4,K)-t(W+.4,K),.8,t(W,K-.4)-t(W,K+.4)).normalize();a.position.set(W,j,K),a.scale.set(ut,xt,1),a.quaternion.setFromUnitVectors(new O(0,0,1),Lt),a.rotateZ(-Ct),a.updateMatrix(),V.setMatrixAt(V.count++,a.matrix)}function U(W,K,j,ut=1){const xt=K.clone().add(j).multiplyScalar(.5);a.position.copy(xt),a.quaternion.setFromUnitVectors(new O(0,1,0),j.clone().sub(K).normalize()),a.scale.set(ut,K.distanceTo(j)/.51,ut),a.updateMatrix(),W.setMatrixAt(W.count++,a.matrix)}return{root:n,add(W,K){s.set(W,{data:K,buckets:Xo(K.buildings||[]),cache:new Map}),o.x=1/0},remove(W){s.delete(W),r=r.filter(K=>K.id!==W),o.x=1/0},update(W,K,j,ut=1){if(!j)return;const xt=Math.pow(1-ve.clamp(ut,0,1),2);T.material.emissive=new oe(16769186),T.material.emissiveIntensity=xt*2,b.material.emissive=new oe(15612708),b.material.emissiveIntensity=xt*1.4;const Ct=globalThis.matchMedia?.("(prefers-reduced-motion: reduce)").matches;if(n.visible=j.position.y-t(j.position.x,j.position.z)<150,!!n.visible){if(o.distanceTo(j.position)>60){o.copy(j.position);const Lt=[];for(const[ot,pt]of s){const vt=[];for(const[q,H]of(pt.data.roads||[]).entries()){const mt=H[0];let dt=1/0,J=-1/0,at=1/0,Q=-1/0;for(let R=0;R<mt.length;R+=2)dt=Math.min(dt,mt[R]),J=Math.max(J,mt[R]),at=Math.min(at,mt[R+1]),Q=Math.max(Q,mt[R+1]);const lt=Math.hypot(Math.max(dt-j.position.x,0,j.position.x-J),Math.max(at-j.position.z,0,j.position.z-Q));lt<220&&vt.push({index:q,road:H,distance:lt})}const Ut=[];for(const{index:q,road:H}of vt.sort((mt,dt)=>mt.distance-dt.distance).slice(0,32))pt.cache.has(q)||pt.cache.set(q,L3([H],pt.data.buildings||[],pt.buckets)),Ut.push(...pt.cache.get(q));for(let q=0;q<Ut.length;q++){const H=Ut[q];let mt=1/0;for(let dt=0;dt<=8;dt++){const J=ur(H,dt/8);mt=Math.min(mt,Math.hypot(J.x-j.position.x,J.z-j.position.z))}if(mt<220)for(let dt=0;dt<(H.person&&H.length>60?3:1);dt++){const J=(q*.61803398875+dt*.28+.23)%1;Lt.push({id:ot,route:dt?{...H,offset:H.offset+dt*.48}:H,sourceRoute:H,seed:J,progress:J,distance:mt})}}}const Yt=r;r=Lt.sort((ot,pt)=>ot.distance-pt.distance).slice(0,36);for(const ot of r){const pt=Yt.find(vt=>vt.id===ot.id&&vt.sourceRoute===ot.sourceRoute&&vt.seed===ot.seed);pt&&(ot.progress=pt.progress)}}for(const Lt of l)Lt.count=0;r.forEach((Lt,Yt)=>{const{route:ot,seed:pt}=Lt,vt=ot.person?.85+pt*.55:4+pt*3;if(Ct||(Lt.progress+=Math.min(W,.1)*vt/ot.length),!ot.person&&Lt.progress>=1){const R=ur(ot,0),yt=ur(ot,1);Math.min(Math.hypot(R.x-j.position.x,R.z-j.position.z),Math.hypot(yt.x-j.position.x,yt.z-j.position.z))>100?Lt.progress=0:Lt.progress=1}const Ut=Lt.progress%2,q=ot.person?Ut<=1?Ut:2-Ut:Lt.progress,H=ur(ot,q);ot.person&&(H.heading+=Math.floor(Lt.progress)*Math.PI+ve.smoothstep(Lt.progress%1,.94,1)*Math.PI);const mt=Math.hypot(H.x-j.position.x,H.z-j.position.z),dt=1;if(mt>250)return;const J=e>.2?e-.035:ot.person&&/foot|pedestrian|path/.test(ot.kind)?.085:.125,at=t(H.x,H.z)+J,Q=H.heading,lt=(R,yt,L)=>new O(H.x+Math.cos(Q)*R+Math.sin(Q)*L,at+yt*dt,H.z-Math.sin(Q)*R+Math.cos(Q)*L);if(I(H.x,H.z,at+.004,ot.person?.58:1.15,ot.person?.42:2.25,Q),ot.person){const R=Lt.progress*ot.length*6+pt*10,yt=-.015*(1-Math.cos(R*2)),L=.035;if(pt>.55){const B=lt(.28,.89,.05);N(_,B.x,B.y,B.z,.24,.3,.17,0,Q)}else if(pt<.22){const B=lt(0,1.8,.03);N(_,B.x,B.y,B.z,.28,.1,.3,0,Q)}P.setColorAt(P.count,new oe([6980224,10519397,5467527,10183264,13945259][Yt%5])),N(C,H.x,at+.93+yt,H.z,.2,.15,.14,0,Q);const $=lt(0,1.73+yt,L);N(A,$.x,$.y,$.z,.145,.09,.145,0,Q),N(F,H.x,at+(1.62+yt)*dt,H.z,.14*dt,.18*dt,.14*dt),N(P,H.x,at+(1.15+yt)*dt,H.z,.23*dt,.36*dt,.15*dt,0,Q);for(const B of[-1,1]){const w=Math.sin(R)*B*.3,S=Math.max(0,Math.sin(R)*B)*.1,z=lt(B*.12,.93+yt,0),Z=lt(B*.12,.12+S,-w);Z.y=t(Z.x,Z.z)+J+.12+S;const tt=z.clone().add(Z).multiplyScalar(.5),ct=z.distanceTo(Z),gt=Math.sqrt(Math.max(0,.44*.44-ct*ct/4));tt.x+=Math.sin(Q)*gt,tt.z+=Math.cos(Q)*gt,N(y,Z.x,Z.y-.055,Z.z+.025*Math.cos(Q),.1,.065,.18,0,Q),I(Z.x,Z.z,t(Z.x,Z.z)+J+.005,.16,.23,Q),U(D,z,tt,dt),U(D,tt,Z,dt);const _t=lt(B*.19,1.33+yt,L*.5),Dt=lt(B*.25,1.08+yt,w),Bt=lt(B*.26,.92+yt,w*.55);U(k,_t,Dt,dt*.85),U(k,Dt,Bt,dt*.85)}}else{g.setColorAt(g.count,new oe([14276556,6847880,12040106,3621709,9998457][Yt%5])),N(g,H.x,at+.65*dt,H.z,1.7*dt,.65*dt,4.1*dt,0,Q),N(x,H.x,at+1.02*dt,H.z,.78*dt,.65*dt,1.4*dt,0,Q),N(v,H.x,at+1.54,H.z,1.24,.1,1.85,0,Q);for(const R of[-1,1]){const yt=lt(R*.72,1.19,0);N(v,yt.x,yt.y,yt.z,.075,.65,.085,0,Q);const L=lt(R*.55,.77,-2.04);N(b,L.x,L.y,L.z,.34,.18,.055,0,Q)}for(const R of[-1,1]){const yt=lt(0,.5,R*2.06);N(m,yt.x,yt.y,yt.z,1.42,.1,.09,0,Q)}for(const R of[-1,1]){const yt=lt(R*.94,1.12,.72);N(m,yt.x,yt.y,yt.z,.18,.13,.24,0,Q)}if(xt>.15){const R=lt(0,.025,4.8);N(M,R.x,R.y,R.z,1.8,4,1,-Math.PI/2,0,-Q)}for(const R of[-1,1]){const yt=lt(R*.56,.75,2.04);N(T,yt.x,yt.y,yt.z,.32,.18,.055,0,Q)}for(const R of[-1,1])for(const yt of[-1.3,1.3]){const L=lt(R*.85,.34,yt);N(p,L.x,L.y,L.z,.34*dt,.2*dt,.34*dt,0,Q,Math.PI/2)}}});for(const Lt of l)Lt.instanceMatrix.needsUpdate=!0,Lt.instanceColor&&(Lt.instanceColor.needsUpdate=!0),Lt.computeBoundingSphere()}},dispose(){n.traverse(W=>{W.geometry?.dispose(),W.material?.dispose(),W.isInstancedMesh&&W.dispose()}),i.remove(n)}}}const Ze={n:160,x:-25e3,z:-3e3,width:5e4,depth:43e3,heights:[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,8,9,13,13,11,12,8,5,6,0,13,47,78,12,13,20,17,28,31,31,30,31,30,31,30,33,36,34,36,37,47,58,31,39,40,42,46,49,49,54,57,51,46,38,35,36,35,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,3,15,16,17,17,17,18,13,6,0,8,14,18,43,11,20,23,23,29,35,35,36,36,40,42,39,42,42,42,40,43,61,86,43,42,44,49,53,56,57,61,61,56,52,41,38,34,41,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,6,8,9,8,7,4,2,1,1,2,4,6,8,14,21,22,19,22,24,13,7,3,9,20,20,16,11,22,26,32,33,42,45,34,28,46,54,51,49,43,46,47,48,46,50,45,42,44,53,56,60,63,63,62,59,56,47,45,45,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,8,14,16,16,15,14,2,2,3,3,2,2,11,3,14,22,23,22,23,18,11,10,9,14,20,21,16,22,27,31,33,41,44,52,38,41,56,61,61,57,46,47,52,57,52,50,51,53,49,58,63,66,67,64,62,61,63,52,51,51,44,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,5,10,14,7,26,8,8,6,10,10,8,8,6,5,5,2,14,18,26,25,23,16,12,10,13,15,22,23,22,33,33,37,39,49,52,54,43,49,61,62,63,61,54,55,58,61,61,59,62,64,60,67,70,68,70,67,65,66,66,56,56,54,50,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5,10,15,19,26,43,34,26,23,20,19,15,19,21,22,22,13,14,20,26,23,19,13,9,10,16,14,22,28,28,36,37,41,45,58,60,58,55,59,63,68,60,61,64,63,71,67,65,63,70,73,71,71,77,74,74,71,72,72,68,65,63,59,53,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,9,14,18,23,59,58,42,38,32,24,19,22,29,34,38,34,34,16,21,23,23,20,14,15,20,19,15,24,34,30,38,40,44,46,63,60,55,64,69,77,69,60,65,65,70,73,72,68,67,77,80,81,77,76,78,81,76,76,76,73,74,68,64,60,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,6,5,0,0,0,0,0,0,0,0,1,1,12,17,1,12,73,64,36,37,33,24,21,23,34,39,45,44,39,20,26,25,24,27,20,20,28,25,23,26,34,36,40,45,50,56,64,66,61,66,76,83,73,70,69,69,74,74,75,76,75,79,82,85,87,84,86,82,81,82,80,79,77,72,68,66,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,1,6,7,7,6,5,4,2,2,3,5,3,16,20,5,24,105,123,52,34,32,25,25,23,39,45,48,49,46,30,35,32,27,34,29,26,29,28,34,33,38,43,38,47,56,63,66,69,72,78,83,89,81,84,82,81,79,78,78,88,84,83,84,87,92,93,91,87,86,87,85,83,81,79,73,70,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,5,10,0,2,16,16,14,0,7,4,9,11,10,11,4,10,16,22,119,122,43,31,30,28,28,30,40,52,52,54,52,38,39,34,33,41,37,37,35,35,43,39,47,49,41,50,57,66,71,78,84,85,88,88,87,87,89,92,85,83,89,94,91,90,86,89,96,95,94,90,88,89,92,88,88,85,81,75,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,3,4,2,9,8,6,6,6,6,9,12,2,9,10,24,94,59,56,39,16,8,15,26,30,31,29,27,26,26,22,35,35,34,37,40,37,36,38,41,57,62,60,58,52,51,46,47,56,58,53,53,46,60,57,62,64,57,60,70,70,75,82,91,94,95,97,111,118,118,115,111,101,95,101,102,98,101,102,97,92,94,100,104,99,101,103,97,93,84,79,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,12,12,9,4,14,14,12,11,2,5,3,18,4,14,43,83,120,72,76,28,20,14,19,32,38,35,28,28,27,32,32,33,40,42,47,46,42,44,48,41,65,76,71,64,60,63,57,59,61,67,62,61,59,64,60,69,66,62,63,72,83,77,78,80,86,88,101,117,136,139,123,120,111,105,107,109,103,104,104,96,93,97,103,109,112,105,106,99,92,88,82,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,0,20,18,22,18,13,12,15,15,9,5,7,9,6,15,36,51,65,66,57,43,25,28,26,29,37,42,38,33,42,33,31,34,32,49,56,50,47,49,51,50,44,68,88,91,72,64,66,65,68,75,76,74,67,72,68,70,73,69,67,69,79,88,79,76,84,80,86,108,128,145,158,136,125,118,117,114,114,110,110,110,91,92,97,104,114,120,113,108,98,98,91,89,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,3,8,5,18,20,21,21,17,20,25,23,17,11,10,10,12,27,28,55,62,66,57,49,31,37,35,33,41,45,42,38,48,45,37,38,40,49,59,56,56,58,53,51,48,83,99,101,90,64,73,74,73,85,87,85,78,81,72,79,79,74,71,79,83,88,86,84,85,87,83,112,128,141,154,146,133,135,131,123,118,113,114,115,92,90,98,105,115,118,115,108,98,99,96,96,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,4,6,8,13,10,20,21,21,26,24,23,28,25,24,19,16,15,26,35,39,62,70,64,58,53,34,38,43,41,47,46,46,41,48,52,53,51,52,59,63,64,71,62,57,55,58,92,106,113,110,72,82,81,82,87,96,93,91,86,84,85,86,82,77,79,87,92,97,86,86,96,93,114,123,135,147,152,145,147,141,134,127,123,122,116,101,100,99,105,114,117,116,109,99,96,102,107,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,23,12,11,8,14,21,20,19,23,29,31,29,29,34,37,31,26,34,38,50,51,69,71,68,69,70,46,43,52,63,73,62,50,46,51,53,58,64,60,66,71,73,77,70,70,69,63,101,119,121,119,94,89,88,93,98,106,100,97,95,90,89,92,84,84,79,88,101,111,94,95,109,107,120,126,131,141,157,155,157,152,137,132,128,126,119,116,113,108,111,118,119,118,114,108,102,109,106,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,16,17,18,20,23,23,22,23,27,34,32,35,35,39,42,41,39,50,47,49,54,67,69,74,78,74,53,56,57,74,90,83,60,54,59,60,65,71,69,72,78,77,81,81,84,81,80,113,121,122,124,108,103,99,105,113,116,111,106,104,95,91,96,96,90,86,87,104,120,113,111,123,122,128,134,135,143,166,164,164,156,140,138,135,133,131,128,123,126,121,124,123,123,120,112,112,111,122,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,5,3,1,12,20,23,27,27,30,30,26,44,40,41,41,43,47,49,47,56,57,54,56,62,70,77,79,81,66,78,69,78,85,88,75,62,67,71,75,83,79,81,83,82,89,95,93,92,109,122,130,129,126,114,117,113,120,130,131,126,116,110,105,100,104,104,101,102,104,113,133,130,131,134,139,136,145,144,149,170,173,168,164,149,150,147,143,141,135,135,135,130,127,129,128,127,121,117,140,214,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,5,8,10,12,20,23,28,37,36,38,32,27,50,51,47,44,50,52,57,57,57,61,61,60,66,74,78,81,85,77,80,85,89,92,94,86,74,78,81,83,91,84,83,87,88,97,107,106,112,122,133,139,140,134,126,133,130,133,142,143,138,128,119,120,116,115,109,111,116,123,123,144,141,140,144,156,151,161,154,158,174,175,168,171,156,159,161,152,150,144,141,137,135,132,136,133,132,133,131,167,212,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,1,6,7,12,17,24,25,30,38,42,43,44,43,44,59,53,50,48,55,57,60,65,58,62,66,68,77,76,83,85,86,85,83,91,89,101,104,108,95,93,99,99,105,95,94,99,97,95,115,117,123,129,148,151,150,145,153,152,143,146,150,148,147,142,134,136,131,127,122,120,124,133,137,154,156,157,166,166,162,173,161,169,179,185,179,180,168,171,168,162,160,153,152,143,146,141,142,145,139,135,138,150,137,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,2,3,3,3,7,7,6,10,8,12,19,30,32,35,41,45,48,52,58,63,72,62,55,57,58,64,64,66,64,62,76,87,84,84,97,91,95,93,99,104,98,110,123,133,118,109,122,121,114,117,114,116,112,99,113,122,133,139,169,172,173,172,168,164,162,167,163,156,152,154,147,149,145,140,140,131,133,142,152,169,170,183,192,198,174,183,172,176,190,194,190,188,183,179,174,171,168,164,181,150,159,153,147,149,145,135,136,148,149,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,5,2,3,3,3,5,13,13,15,13,20,21,21,34,41,41,45,51,56,60,63,69,80,76,71,68,61,66,72,70,80,71,80,93,89,95,110,102,102,105,108,109,106,123,138,139,136,116,133,134,134,132,121,126,124,117,116,126,141,153,182,188,189,184,175,175,170,179,175,172,166,167,165,170,168,157,154,148,142,148,161,182,185,189,214,253,196,192,193,191,199,206,202,198,192,184,183,178,173,169,175,163,167,174,162,147,145,137,140,151,150,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,5,8,7,7,10,8,3,7,12,17,20,22,34,38,31,36,43,51,53,57,65,68,69,75,88,87,82,78,69,68,75,77,86,90,86,92,96,97,109,109,106,113,116,110,112,132,138,147,143,130,137,144,153,136,129,139,148,141,133,138,150,167,189,197,192,189,189,184,178,186,183,184,192,185,180,188,183,173,162,159,156,161,169,192,199,202,225,298,266,207,209,203,207,218,215,201,203,198,199,193,179,167,164,178,173,186,176,155,146,142,142,150,153,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,1,2,1,5,16,16,19,15,9,10,12,18,23,33,38,43,41,48,53,53,57,67,72,76,78,86,95,98,95,91,84,76,76,82,89,100,95,97,102,101,109,113,112,116,123,121,113,143,141,150,148,142,140,150,153,145,142,162,163,155,159,154,162,180,195,204,202,202,208,198,193,197,197,200,210,205,199,203,194,183,170,168,174,179,187,199,207,212,224,286,288,228,222,216,221,228,224,212,220,216,208,202,190,173,181,185,176,185,171,164,149,143,137,144,147,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,3,12,14,4,2,2,3,5,6,8,9,14,20,25,27,28,15,21,19,26,24,39,41,47,50,57,63,66,65,75,77,81,88,95,100,103,103,100,93,87,85,87,99,103,104,104,108,107,113,117,116,121,127,129,121,155,151,152,158,151,152,150,155,158,157,173,173,171,181,179,176,186,201,212,212,216,221,214,203,207,215,217,218,221,224,217,210,201,187,182,191,191,200,213,214,215,218,226,243,240,237,236,234,239,238,241,240,223,212,204,196,188,192,190,182,187,176,168,153,142,135,142,152,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,7,10,20,20,14,3,8,3,1,12,14,16,26,27,33,32,34,25,25,24,33,30,43,47,53,54,65,70,77,77,70,83,88,100,97,105,108,108,106,98,99,101,95,103,109,113,114,116,114,117,121,122,127,132,136,134,162,161,158,160,171,169,157,167,176,176,179,187,197,206,214,206,198,210,214,226,226,232,230,220,226,234,235,234,242,243,231,225,218,211,198,203,206,208,224,221,221,225,226,245,247,248,248,254,250,252,254,243,232,221,210,198,202,201,194,187,186,186,172,165,141,141,147,160,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,2,3,6,8,3,10,15,16,25,27,25,18,17,21,17,28,28,29,51,59,48,45,49,47,42,39,41,47,66,68,69,73,86,81,81,87,93,92,101,107,114,117,124,125,118,125,122,128,130,125,127,123,128,133,129,129,135,140,136,145,152,154,175,185,180,186,194,198,196,190,211,224,221,221,222,258,270,279,271,235,242,240,245,248,249,248,256,260,267,271,277,282,265,263,255,252,232,226,226,230,234,242,244,251,255,273,274,280,270,295,276,272,269,251,239,229,220,213,220,218,218,204,198,186,174,170,163,160,159,167,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,5,9,26,16,5,11,16,17,20,12,18,33,32,38,28,27,30,41,49,53,57,62,59,56,56,58,51,45,46,52,61,76,73,80,98,93,88,99,101,103,104,109,116,125,141,170,173,140,141,140,136,134,134,130,141,146,135,137,142,147,152,155,162,164,179,189,190,199,212,207,200,196,226,235,233,241,245,283,290,295,279,249,252,248,253,255,258,260,260,269,292,290,288,301,278,283,275,282,268,285,264,256,242,244,255,260,270,360,307,281,296,307,294,281,273,250,241,231,220,216,228,228,229,225,204,189,171,171,181,173,168,178,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,4,7,11,31,33,30,29,24,24,25,25,27,35,36,42,46,37,34,39,41,47,62,67,66,70,66,61,69,58,53,52,56,66,77,81,82,99,111,106,104,117,115,112,115,134,150,149,176,240,154,153,145,140,136,141,138,150,155,145,148,152,153,165,166,168,180,181,195,196,195,227,219,223,216,237,248,253,260,265,307,291,291,272,264,262,260,267,266,272,278,283,285,298,308,309,310,308,293,298,305,304,303,281,279,253,245,262,270,278,352,311,293,316,305,301,285,273,253,243,234,229,233,237,235,236,228,209,200,179,176,187,183,182,183,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,3,5,7,10,1,14,29,29,38,39,35,31,32,32,82,82,38,47,45,47,39,46,46,50,61,75,70,74,71,72,79,71,67,67,76,80,82,89,87,101,116,124,114,127,132,133,133,178,235,161,158,196,159,159,153,144,144,150,152,156,161,157,161,167,167,177,174,177,197,186,203,212,210,235,233,238,246,251,264,279,291,290,300,283,276,267,280,279,272,278,283,290,294,300,299,306,312,322,325,354,303,315,314,314,302,294,291,268,257,266,279,285,296,302,310,322,303,294,285,273,256,255,255,235,246,239,239,235,221,205,197,187,188,189,189,186,185,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,5,6,6,7,9,11,13,16,4,20,32,34,41,41,40,34,36,41,64,64,45,61,56,51,45,56,56,60,67,81,79,75,77,84,85,84,81,80,96,98,96,92,96,106,115,126,138,136,149,152,151,177,232,167,163,164,168,173,166,169,156,163,166,164,165,167,172,177,183,187,192,194,207,203,217,225,225,229,245,256,263,266,276,295,298,297,288,287,286,283,290,291,288,292,296,305,306,305,304,318,322,333,336,352,320,327,324,315,310,310,305,270,277,276,285,293,299,308,320,321,309,296,288,277,256,259,259,243,247,250,248,234,216,205,196,189,196,194,191,189,191,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,1,8,11,0,2,13,15,17,19,22,22,36,41,45,46,47,37,44,54,56,49,51,54,64,65,71,58,64,70,77,81,91,87,87,87,98,98,94,91,97,112,108,107,97,100,113,121,127,143,149,163,166,169,183,201,171,174,173,172,179,184,186,171,173,172,175,178,175,184,187,195,197,215,216,219,223,231,233,236,241,246,267,275,282,283,298,333,322,300,302,310,305,303,301,305,309,310,319,319,314,318,330,334,339,346,347,341,335,333,334,325,318,314,320,342,299,288,300,309,316,331,321,311,300,292,282,260,259,247,247,268,265,261,249,225,212,205,205,200,200,198,190,196,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,3,9,4,2,3,2,3,3,4,17,24,33,41,46,50,49,62,68,60,68,67,59,59,63,69,73,87,76,69,84,94,94,99,99,99,107,121,119,105,94,109,127,119,115,115,105,125,129,135,146,163,172,178,200,216,211,179,181,181,181,184,187,188,183,184,184,186,200,199,202,211,213,215,221,228,236,237,250,250,249,266,272,279,293,299,301,330,358,349,317,312,318,316,319,319,320,325,331,336,330,327,339,343,351,350,355,354,348,341,337,341,333,320,305,359,394,326,293,305,310,313,327,329,310,299,296,280,267,262,279,302,285,272,262,252,239,220,222,247,219,208,208,200,200,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10,16,8,5,7,7,13,11,11,18,29,30,43,51,54,55,73,76,79,81,77,72,73,71,74,92,95,90,79,93,104,106,109,113,110,122,136,137,128,121,126,136,134,128,128,117,132,137,148,160,176,186,191,213,230,198,193,193,193,195,197,195,195,195,195,197,201,212,225,218,230,231,232,233,244,250,257,261,264,266,288,295,312,314,317,316,348,332,324,324,320,320,324,335,337,334,335,347,350,343,347,359,356,364,367,365,363,355,347,343,350,348,331,316,329,341,316,307,309,315,308,325,337,316,308,297,286,271,275,336,318,309,269,256,248,248,222,221,232,220,225,221,224,222,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,9,21,16,10,14,20,30,21,18,31,43,44,46,51,58,59,66,75,88,88,88,82,85,82,81,103,101,86,87,99,109,116,120,120,126,135,151,153,147,144,142,143,146,144,147,142,135,138,149,169,186,196,201,216,230,216,213,204,207,202,211,208,209,206,204,213,214,233,236,238,241,249,249,249,256,265,279,280,280,276,307,314,331,340,327,330,330,333,332,341,340,339,335,346,349,350,348,361,366,364,364,366,369,371,374,377,376,362,363,385,362,358,342,331,329,321,320,313,318,322,318,331,341,331,320,311,299,310,283,312,336,324,273,282,268,244,223,223,225,229,233,233,237,233,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,9,30,29,16,19,27,41,27,57,130,90,49,54,63,67,64,69,74,86,91,97,96,99,95,99,109,105,91,99,115,121,120,125,131,142,151,157,167,159,152,151,155,166,163,158,158,151,158,181,167,205,216,220,226,237,232,240,226,219,213,220,221,218,219,218,230,229,245,246,258,258,261,266,265,271,274,294,304,301,307,326,335,348,359,351,345,347,348,350,362,372,373,369,361,373,370,370,375,381,381,376,384,379,380,380,382,374,370,381,390,369,363,345,343,344,329,322,318,322,332,327,329,348,340,324,316,308,315,277,284,293,285,304,320,273,243,228,230,227,236,239,244,249,243,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,19,34,36,28,22,28,43,61,108,155,114,57,63,74,75,78,73,78,92,100,110,109,107,104,109,118,119,100,108,117,123,129,134,143,151,163,175,173,177,169,168,172,180,177,182,186,179,186,203,193,223,232,239,240,248,246,253,247,237,231,230,229,230,240,248,257,251,254,261,267,274,273,275,283,285,288,320,314,319,317,345,355,366,369,379,368,363,369,374,383,395,405,397,388,399,390,384,387,393,395,396,409,393,394,387,387,380,382,383,380,375,370,368,356,352,342,327,324,335,335,333,363,369,347,326,318,315,298,277,279,277,286,295,261,239,233,231,231,233,233,249,271,346,324,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,7,22,40,49,49,45,38,57,71,110,118,94,65,72,81,83,76,84,80,91,104,120,116,116,113,114,132,125,117,135,148,132,150,153,161,172,180,196,199,193,185,188,189,192,192,199,205,206,205,209,212,229,237,243,251,253,260,256,253,251,247,243,243,243,256,266,275,274,270,288,281,285,287,287,293,298,304,338,331,327,332,363,369,374,379,398,389,383,392,391,406,409,423,414,411,411,403,396,401,407,408,443,499,413,407,393,395,402,396,391,384,376,383,386,376,370,356,345,334,348,357,398,406,357,351,329,326,322,307,286,279,268,283,272,240,237,233,233,234,235,238,242,266,345,343,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5,8,18,39,60,69,68,57,59,63,83,97,79,72,83,102,100,90,91,85,92,102,123,122,122,122,125,144,126,136,164,168,159,166,168,172,189,193,201,226,205,199,203,210,205,212,215,221,220,227,226,225,238,243,251,259,264,273,266,260,261,263,258,258,261,270,278,286,288,303,307,295,298,305,308,316,321,327,351,346,341,345,381,381,387,391,407,408,415,420,416,433,436,439,437,423,425,422,413,415,412,411,446,525,426,417,400,402,410,405,393,388,404,393,405,404,383,368,353,344,351,383,410,349,367,347,341,337,325,311,301,272,269,272,289,277,247,233,235,241,242,243,240,244,246,259,0,0,0,0,0,0,0,0,0,0,0,0,0,0,7,10,17,43,71,90,83,64,53,67,74,80,80,82,88,120,124,129,100,101,101,105,131,129,126,124,131,150,139,143,167,180,175,178,181,189,191,199,209,234,229,217,215,227,224,233,231,237,246,259,244,243,251,254,260,269,278,283,279,273,273,279,280,275,280,288,295,298,301,329,329,318,326,328,325,335,344,345,360,360,366,374,396,395,404,407,418,431,440,441,442,455,459,453,445,436,437,437,437,426,429,460,436,446,428,422,411,403,411,408,402,395,422,406,414,426,386,368,365,361,377,393,411,393,392,361,350,335,325,312,298,276,266,269,342,339,269,241,245,250,256,248,245,241,236,233,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5,14,18,42,77,80,113,62,51,66,73,81,89,99,102,122,136,145,124,120,114,114,140,142,135,135,137,168,167,164,173,195,191,188,192,203,198,206,220,243,256,240,230,237,238,252,259,261,277,275,273,273,259,267,268,282,296,309,297,291,292,296,298,288,295,312,313,316,315,342,364,361,358,343,339,351,361,363,375,379,381,390,410,409,410,415,442,453,456,457,466,469,477,487,465,455,451,451,451,444,457,468,455,455,433,436,426,413,414,411,410,395,394,399,416,473,399,376,370,399,420,372,380,384,367,358,342,328,322,306,291,280,270,271,314,293,261,255,252,255,243,266,256,251,245,259,0,0,0,0,0,0,0,1,1,1,0,0,2,3,11,20,25,34,58,119,120,56,58,67,76,94,112,121,111,116,130,148,150,128,127,128,148,153,144,149,157,189,193,182,185,200,209,198,195,214,218,222,235,260,261,247,252,256,253,265,275,283,293,296,304,298,269,281,284,293,314,350,324,312,313,309,312,305,311,328,329,331,335,375,408,408,385,363,368,370,379,383,393,407,397,400,419,422,424,427,460,464,471,469,487,493,535,561,543,475,469,468,464,484,520,475,463,464,445,445,439,430,425,422,409,394,397,402,407,476,396,377,363,405,444,366,369,363,364,353,334,318,314,299,286,281,278,265,258,256,248,253,262,264,267,267,259,261,250,268,0,0,0,0,0,0,3,5,2,2,4,6,6,5,7,23,30,38,48,97,65,53,58,72,82,100,121,127,125,120,124,152,160,143,141,147,160,157,158,167,171,196,210,207,202,209,211,211,207,232,244,245,252,279,280,264,268,272,267,279,293,300,305,325,325,311,288,289,303,310,333,388,354,332,329,330,326,324,328,343,346,351,355,407,427,426,404,390,398,386,396,410,414,423,409,409,433,443,452,455,475,482,483,484,507,520,556,600,557,496,486,482,486,503,573,543,470,468,458,462,456,440,428,424,411,406,427,428,420,419,388,371,363,365,395,389,407,372,354,338,319,308,307,295,286,283,278,265,267,282,255,247,263,259,260,259,263,263,265,252,0,0,0,1,4,7,6,7,10,12,14,18,17,11,14,38,33,44,43,54,61,62,64,88,106,113,120,131,147,141,143,150,189,193,178,179,179,190,197,202,201,226,246,250,243,230,231,246,247,262,277,284,306,309,308,302,307,305,298,304,325,340,352,356,358,344,318,324,339,350,359,370,368,374,372,366,360,358,366,371,382,384,389,435,458,457,442,432,423,488,564,495,451,462,453,455,468,485,495,503,518,520,511,504,502,540,552,552,569,545,522,515,572,540,516,506,497,486,472,463,456,442,426,420,414,409,426,419,408,402,389,380,374,372,371,356,364,347,316,316,310,306,299,284,274,274,268,266,265,288,280,264,254,248,246,252,272,302,288,240,0,0,2,2,0,0,11,11,17,20,20,25,24,19,24,45,47,58,48,56,65,68,70,85,106,116,125,145,151,153,148,169,195,201,203,199,193,196,204,218,223,226,251,265,264,240,255,267,264,278,285,293,307,334,330,327,336,325,323,328,342,349,368,378,383,368,346,350,358,372,385,389,391,394,399,385,378,380,385,392,400,415,412,439,455,460,458,456,449,471,513,490,480,493,481,478,481,499,513,517,540,536,532,520,521,547,556,567,581,556,540,523,601,516,510,497,491,484,464,456,449,439,420,411,412,409,415,402,400,405,391,383,376,373,371,350,332,326,320,311,307,305,304,280,271,272,269,263,270,339,327,256,242,242,241,248,286,338,327,251,0,0,0,5,4,5,9,17,26,29,26,33,31,27,26,53,56,61,64,61,68,71,81,99,120,127,141,160,160,157,157,173,208,211,214,218,216,201,216,226,244,249,270,281,285,261,288,299,286,289,299,304,315,341,350,354,356,346,349,357,365,364,384,402,403,390,384,384,384,397,413,416,415,417,423,405,401,397,395,413,417,434,439,442,455,474,482,481,476,483,484,496,502,520,509,503,500,520,531,534,552,551,547,545,561,571,598,585,593,636,606,533,532,502,502,492,490,480,465,456,450,445,419,414,414,410,403,405,409,388,392,384,377,370,366,350,344,335,325,311,309,305,297,281,269,268,266,260,260,298,291,251,246,237,240,246,261,312,288,234,0,0,0,10,8,10,12,26,29,35,27,36,38,33,29,56,63,67,74,75,79,78,91,119,135,157,158,162,165,174,166,170,211,219,217,223,231,219,229,243,256,263,276,292,288,293,301,311,303,311,315,321,341,351,369,378,376,381,376,383,385,386,395,412,439,426,418,413,417,426,443,455,448,444,445,426,419,418,414,430,439,445,462,452,465,496,503,506,497,509,517,516,525,535,526,524,527,534,546,556,564,569,564,570,583,585,631,601,597,677,642,613,531,499,497,493,487,473,457,451,443,437,425,419,415,411,407,405,423,324,403,387,389,373,369,352,347,339,330,319,314,303,291,277,272,264,261,260,254,249,248,248,276,235,238,237,213,227,220,229,0,0,0,13,12,12,19,27,30,34,34,40,41,39,36,47,62,72,77,92,97,95,101,135,154,171,173,173,177,187,183,184,215,227,224,225,244,238,247,265,268,273,275,295,308,316,321,324,322,339,336,350,368,379,387,403,402,396,402,402,399,403,416,430,463,469,446,447,451,454,483,486,470,468,465,444,443,439,432,446,459,466,476,475,481,510,517,521,514,529,540,543,547,555,550,550,557,551,556,565,584,589,597,595,604,623,622,603,605,602,608,635,561,506,493,490,479,473,453,445,439,432,430,422,418,414,408,403,418,382,401,396,402,371,372,356,352,344,338,321,312,303,290,273,269,265,260,259,255,254,266,259,262,227,230,228,208,202,211,231,0,0,12,16,14,16,23,24,29,37,43,43,44,45,44,49,57,68,85,92,99,108,113,139,154,174,178,184,193,194,208,208,224,231,238,239,254,257,264,277,287,291,282,293,323,329,333,341,358,369,375,386,393,408,414,426,419,408,419,416,413,425,444,464,476,497,474,473,475,488,514,535,490,487,485,468,467,461,480,470,474,488,494,509,512,521,534,539,530,547,557,563,566,572,578,578,584,585,581,578,606,614,621,619,624,686,662,628,615,584,582,575,559,516,501,491,481,470,453,442,439,433,434,426,423,420,411,407,406,422,390,386,383,376,374,360,357,347,340,322,310,298,288,271,265,260,256,254,254,279,320,276,217,217,224,224,207,207,212,218,0,0,7,13,13,16,25,28,32,40,41,46,47,49,52,58,61,64,75,93,96,104,114,144,152,170,182,186,200,208,210,222,229,241,250,255,269,282,285,292,302,307,296,304,317,343,351,359,380,393,406,411,421,431,435,446,437,435,444,441,435,441,468,490,505,521,495,494,498,517,521,567,506,508,509,495,497,507,553,498,489,495,507,532,540,534,547,558,551,569,572,576,584,588,592,602,612,609,605,598,621,631,629,625,638,725,705,653,620,591,577,575,569,529,512,493,481,471,453,443,439,435,433,427,424,421,412,410,403,396,392,389,387,384,377,358,355,347,338,325,314,300,291,276,267,275,266,253,252,281,294,246,233,217,220,219,206,204,209,213,0,0,3,5,12,16,28,32,33,37,42,48,51,52,57,96,77,69,70,97,102,105,114,136,156,170,180,189,201,216,217,226,239,247,258,270,300,307,300,306,311,318,315,318,324,355,373,382,388,414,423,437,445,463,470,469,466,458,462,467,468,465,499,509,530,546,515,515,517,534,541,554,537,539,534,525,532,543,555,519,516,526,534,550,552,552,562,570,574,595,592,595,609,612,618,624,633,623,625,623,640,650,648,646,652,642,649,630,614,591,585,575,567,542,510,496,484,472,452,444,439,437,440,430,424,421,413,410,407,404,396,394,390,380,372,360,355,347,340,326,315,306,298,284,274,327,313,256,242,231,220,213,300,221,218,218,207,204,202,203,0,0,11,7,13,17,28,32,35,39,45,51,55,58,60,134,93,79,82,100,105,110,113,128,149,169,176,183,207,219,226,238,259,261,263,281,328,336,324,325,336,337,340,340,342,359,387,408,409,437,442,449,460,475,494,496,498,480,480,489,499,498,524,530,555,569,540,535,534,546,560,560,579,580,567,558,560,561,552,539,573,598,586,577,580,580,581,585,622,653,639,624,637,642,658,653,660,646,665,667,673,684,680,673,654,627,600,603,603,597,590,561,559,535,515,506,494,481,451,447,450,447,438,435,428,424,416,415,411,405,398,395,384,372,367,361,358,348,343,325,311,305,301,279,274,320,310,249,231,221,214,206,278,212,214,212,206,203,199,195,0,1,8,12,11,15,22,30,35,40,46,54,58,60,63,108,87,86,86,93,97,107,115,136,145,154,170,181,203,224,235,247,275,283,286,298,356,364,365,350,366,363,361,367,372,381,400,424,434,450,458,465,473,482,498,512,517,501,509,515,519,531,548,561,577,586,558,550,557,564,577,598,608,614,606,594,591,590,584,584,632,634,621,602,609,612,608,631,681,700,672,658,660,669,694,696,695,685,693,701,700,716,711,690,671,657,629,617,605,599,585,564,547,534,523,512,505,494,461,457,464,459,442,439,433,430,420,421,415,408,394,385,376,371,367,353,353,346,336,324,309,300,297,277,269,266,258,241,226,222,217,211,205,205,207,204,198,194,194,185,0,2,4,10,10,13,22,25,29,34,44,53,58,59,63,74,80,88,89,93,97,106,121,147,151,160,172,191,210,216,233,249,280,300,312,325,367,375,374,372,384,383,374,376,397,411,420,435,449,461,472,486,488,520,513,525,527,519,531,541,543,554,581,593,599,600,573,568,576,590,606,628,650,664,645,633,632,626,613,648,670,660,648,633,646,639,639,670,714,705,689,695,695,696,722,732,721,719,715,732,727,736,736,707,688,666,650,626,612,595,591,573,551,545,532,523,517,508,478,474,468,465,457,450,440,434,425,423,411,405,380,376,373,372,369,339,338,332,325,317,308,299,291,280,270,259,252,246,228,219,213,212,204,205,200,198,191,182,187,183,2,3,9,7,12,13,22,25,28,37,42,54,58,61,65,79,82,88,95,109,118,119,122,151,160,176,180,197,224,231,235,250,284,310,325,343,376,382,376,387,398,392,386,397,428,432,439,445,464,485,499,504,513,541,532,536,540,529,550,562,571,577,606,609,615,620,592,597,610,616,633,658,695,714,692,677,676,663,653,692,696,686,673,674,690,679,669,684,718,719,724,721,737,741,748,754,742,747,744,762,761,762,751,733,724,684,657,633,627,610,599,579,568,561,547,538,528,519,492,482,477,478,460,460,448,439,430,431,430,395,375,374,371,369,367,333,329,330,327,314,307,299,290,279,270,263,256,248,229,220,211,206,196,196,192,189,183,179,180,183,4,2,8,9,18,20,24,25,28,40,44,58,61,63,74,84,87,94,99,121,137,135,133,159,169,186,190,205,234,258,254,265,300,315,333,356,401,400,395,405,411,409,408,427,448,455,459,463,482,518,525,524,540,553,544,550,549,544,570,582,591,604,618,623,630,639,615,630,644,645,652,685,714,732,732,718,715,703,698,709,717,708,692,721,731,728,701,713,748,753,752,747,763,777,774,781,768,766,765,779,779,790,791,767,767,704,656,639,641,630,605,591,588,572,563,552,543,532,507,493,484,480,461,463,455,440,433,475,484,413,374,371,367,366,363,333,333,338,339,323,313,300,293,278,267,259,256,245,228,222,213,205,189,181,180,178,176,177,175,174,1,2,8,14,23,31,32,28,35,44,49,67,72,76,84,96,96,102,115,131,142,145,144,172,178,191,200,203,236,274,281,288,316,329,337,365,409,413,414,419,422,426,427,440,456,475,483,487,501,544,549,550,595,580,557,568,557,564,590,599,602,619,629,638,651,656,659,665,660,670,679,749,763,764,765,755,749,755,747,736,755,749,737,735,765,769,755,763,790,787,799,791,801,802,798,805,798,792,788,793,815,811,823,825,826,719,664,653,653,631,612,612,595,584,576,566,557,550,526,510,492,482,466,463,459,449,440,487,478,410,368,367,365,363,359,343,345,343,340,326,313,299,290,275,265,261,259,249,228,221,215,209,189,177,173,168,171,170,169,169,2,4,10,20,27,37,38,34,47,52,53,71,77,90,94,107,110,117,129,140,150,155,152,180,187,197,210,203,243,280,298,309,329,343,352,371,401,418,425,423,429,426,436,454,468,489,506,518,520,565,576,566,599,592,583,583,579,586,603,614,620,633,651,656,671,682,710,719,710,706,710,803,823,813,803,801,788,794,792,788,797,804,792,757,795,803,815,814,825,831,858,836,839,831,821,828,830,821,808,813,867,827,828,892,890,716,685,680,669,631,638,633,606,595,587,575,570,566,543,514,495,480,462,456,454,454,441,435,412,382,367,363,360,357,354,350,352,349,341,322,317,304,294,283,273,270,263,253,228,220,215,206,186,189,189,179,166,166,173,184,7,3,10,21,34,40,44,44,56,58,62,78,98,110,105,113,123,129,133,151,161,166,166,181,194,209,219,223,255,288,309,322,339,355,371,389,407,417,426,437,439,439,449,462,475,506,525,542,548,586,596,584,593,611,608,601,602,611,622,627,640,650,680,682,697,707,777,827,830,820,772,823,848,869,854,860,845,842,850,845,844,851,845,794,821,846,855,857,870,874,890,865,865,857,851,852,853,846,829,828,854,826,843,912,872,737,705,701,693,682,675,662,640,605,596,585,581,575,533,516,501,482,460,456,453,450,440,405,392,378,367,362,358,356,354,348,350,349,354,333,321,317,308,298,288,272,262,248,228,217,211,204,191,200,198,195,175,165,175,235,16,15,20,26,37,47,60,61,65,74,83,110,119,125,123,141,147,151,156,167,174,183,182,196,200,212,225,236,269,300,318,332,361,379,398,409,434,451,462,475,490,490,491,500,501,550,581,603,607,622,633,632,633,645,646,651,657,665,690,677,675,691,724,738,755,771,929,971,982,963,965,878,947,952,962,996,1016,1020,1018,1020,980,932,942,863,904,944,973,994,985,981,981,956,952,942,949,925,913,902,893,879,858,853,849,816,772,741,738,728,717,718,691,676,659,620,606,597,601,603,606,563,527,500,470,466,464,518,437,464,415,375,369,366,362,358,353,351,347,373,403,441,417,353,307,288,282,274,256,244,225,219,213,203,213,212,209,204,196,170,172,186,17,23,29,38,44,52,70,71,77,82,92,115,128,146,138,145,150,163,169,177,182,194,200,200,209,220,236,244,273,310,328,343,371,384,400,419,446,470,484,494,507,516,519,517,545,581,616,640,627,643,654,656,655,667,671,680,688,728,708,697,683,716,747,763,784,806,949,1017,1085,1071,1035,916,958,1004,1026,1045,1077,1102,1110,1085,1031,982,951,928,951,986,1008,1046,1042,1032,1020,1002,1008,1002,1002,983,951,939,930,944,875,866,846,813,780,745,735,727,732,768,708,675,650,618,607,603,617,627,579,538,517,505,486,477,483,519,440,420,406,389,372,368,363,357,352,346,344,354,386,422,392,316,299,281,278,268,273,238,227,223,219,225,215,212,211,211,203,186,158,152,21,24,30,39,54,62,76,81,85,97,103,124,136,155,162,161,170,176,183,184,190,200,206,209,223,237,249,260,286,317,334,351,380,392,408,426,454,477,495,508,520,528,536,539,566,601,646,692,701,654,670,676,683,700,701,704,709,758,719,712,679,707,768,785,805,829,944,1034,1139,1123,1072,946,961,1058,1093,1094,1124,1159,1172,1124,1071,1027,942,974,1015,1028,1045,1076,1087,1084,1067,1056,1071,1046,1035,1024,996,977,966,983,891,868,846,818,792,755,735,739,744,780,715,699,672,615,608,610,646,695,546,530,518,505,487,479,478,495,438,426,425,407,375,369,362,355,350,345,342,340,339,340,325,302,294,277,268,258,278,239,234,229,233,267,224,216,213,207,202,190,167,161,29,33,42,55,67,74,83,88,99,107,111,140,148,168,181,180,191,193,196,195,200,204,209,222,229,249,262,270,300,327,342,362,397,406,416,428,463,476,488,501,516,536,544,552,572,606,653,743,752,669,683,697,701,728,729,728,737,741,736,732,753,729,768,802,827,846,916,992,1039,1024,1021,965,1e3,1092,1140,1131,1169,1204,1214,1168,1136,1039,995,1007,1083,1086,1092,1110,1125,1119,1112,1107,1106,1081,1072,1055,1023,1e3,990,977,901,873,846,827,800,771,750,740,726,727,721,755,766,628,607,617,649,675,536,526,519,516,474,475,468,466,439,431,422,405,380,373,367,360,347,342,339,333,324,322,307,304,285,271,265,254,247,240,235,227,234,287,238,216,211,200,192,187,171,150,39,44,52,62,68,78,89,99,110,119,127,153,163,183,188,197,196,205,208,207,207,215,222,239,239,249,264,274,303,332,350,370,406,424,434,442,466,481,492,501,517,555,557,567,596,694,670,720,718,691,703,724,733,746,751,752,760,765,755,756,787,792,789,792,822,858,901,938,943,945,966,999,1033,1097,1166,1187,1209,1247,1261,1223,1135,1035,1079,1050,1119,1139,1132,1136,1149,1142,1159,1153,1127,1107,1093,1077,1037,1013,1004,972,938,882,853,834,811,776,759,741,727,735,733,715,735,627,606,594,575,570,532,522,518,526,466,466,464,441,425,426,411,398,384,380,373,361,346,336,335,327,323,304,296,289,272,260,255,251,244,253,236,228,225,238,223,205,199,192,179,173,159,138,47,53,61,65,69,76,95,110,120,127,136,169,177,182,185,205,205,214,220,222,218,231,235,251,253,261,269,280,304,337,355,373,415,433,450,462,480,501,505,516,532,553,558,574,608,776,761,683,680,707,734,754,766,764,779,784,787,787,776,775,789,812,835,838,829,842,893,907,916,933,964,1039,1102,1185,1236,1251,1273,1281,1306,1265,1140,1080,1161,1129,1169,1179,1174,1174,1178,1174,1196,1194,1165,1137,1111,1089,1048,1027,1010,999,941,888,850,833,818,778,760,742,730,726,703,680,666,627,600,582,559,541,530,517,505,490,475,466,451,434,411,416,418,416,391,381,376,364,344,333,328,326,318,293,286,277,260,248,241,240,271,301,229,226,226,215,199,200,193,185,169,158,141,134,51,60,73,75,80,83,102,113,123,130,144,169,179,191,195,211,215,222,234,238,234,236,241,262,268,272,282,293,312,353,364,379,422,437,453,473,495,520,531,537,546,553,558,583,629,768,764,677,691,728,753,774,789,797,804,814,816,805,791,798,819,830,855,877,868,856,906,925,944,976,1012,1024,1121,1256,1330,1285,1333,1335,1345,1302,1260,1144,1216,1185,1220,1213,1214,1212,1204,1196,1219,1220,1180,1148,1119,1091,1058,1038,1023,1014,929,898,854,839,820,783,765,746,729,718,697,680,661,625,602,582,569,547,521,512,498,476,454,454,443,429,404,417,427,433,401,380,377,364,344,331,320,315,310,286,282,275,261,240,235,228,287,317,219,221,223,209,191,182,182,179,159,154,146,134,56,66,79,80,83,87,104,123,123,133,154,172,177,192,208,217,227,232,237,243,246,255,262,269,280,281,291,304,330,351,368,386,424,441,459,479,521,539,555,565,563,567,575,598,621,709,684,679,704,755,770,783,807,836,836,840,837,836,813,822,839,861,880,902,918,908,980,1011,1006,1043,1077,1079,1065,1154,1230,1319,1385,1412,1418,1366,1290,1186,1287,1248,1261,1258,1253,1251,1240,1216,1239,1255,1205,1162,1127,1106,1067,1047,1034,1015,931,908,877,844,826,802,785,751,772,731,689,674,656,610,597,579,569,545,518,509,495,481,433,426,430,427,403,415,428,464,418,383,377,363,342,322,314,305,295,281,278,273,264,244,236,228,238,243,214,214,214,205,187,175,170,167,159,150,145,137,66,71,87,87,87,92,120,140,133,142,161,176,184,198,213,233,235,243,249,248,251,268,282,280,287,289,297,309,334,344,362,388,426,445,465,492,535,565,580,594,598,583,590,617,629,660,681,702,715,760,783,802,828,870,872,870,863,861,837,845,866,892,916,949,975,981,1046,1090,1088,1084,1164,1210,1183,1115,1154,1246,1386,1479,1498,1409,1274,1270,1357,1322,1312,1312,1295,1295,1277,1245,1290,1292,1208,1170,1140,1118,1071,1051,1035,1015,945,909,873,843,829,805,788,747,770,723,694,665,641,601,585,573,558,541,523,513,489,481,428,417,417,420,400,404,418,486,385,373,368,356,342,311,310,304,290,276,271,269,259,242,235,231,219,211,205,204,204,199,178,175,170,165,156,154,149,143,67,78,96,98,98,106,132,144,152,157,167,180,191,206,215,240,241,249,258,259,261,277,288,294,298,301,311,320,339,349,367,388,431,454,474,499,539,573,644,672,620,589,600,627,642,684,697,714,736,773,796,820,847,895,900,898,890,886,872,888,913,917,955,984,1018,1046,1105,1136,1166,1136,1237,1278,1316,1197,1230,1257,1314,1521,1579,1457,1320,1380,1390,1376,1365,1350,1343,1350,1303,1325,1359,1289,1222,1168,1143,1119,1079,1056,1036,1014,952,905,871,847,827,798,775,746,726,709,683,665,632,596,577,564,554,531,533,514,479,470,423,410,409,413,393,396,396,409,373,367,365,358,342,305,302,297,281,268,264,261,252,238,232,224,218,212,191,192,194,188,179,178,173,168,152,153,146,143,76,91,105,109,112,123,138,146,157,166,168,203,198,212,220,241,248,254,263,270,271,283,302,305,308,313,321,333,345,365,378,394,439,460,477,497,542,590,694,734,634,643,664,675,652,690,705,718,742,791,807,837,866,915,922,919,914,913,928,980,987,939,997,1028,1063,1087,1165,1173,1213,1199,1262,1356,1379,1263,1252,1412,1307,1444,1611,1477,1398,1455,1421,1434,1417,1396,1395,1392,1327,1342,1343,1277,1202,1169,1146,1125,1071,1056,1038,1038,966,908,874,843,823,785,765,745,717,699,666,651,621,584,568,552,546,529,503,502,477,460,417,412,407,403,391,391,390,385,358,360,363,359,338,297,289,281,276,262,258,253,247,232,221,218,213,208,183,180,178,178,181,180,174,162,149,147,144,140,86,103,113,120,123,130,144,148,154,165,171,219,201,213,221,235,244,254,271,279,284,298,315,314,321,318,329,339,360,375,382,399,449,468,480,498,528,566,664,681,601,691,705,689,652,691,709,726,745,801,823,848,879,935,947,943,935,934,939,1015,1033,971,1021,1050,1090,1104,1218,1256,1278,1272,1262,1399,1421,1372,1301,1544,1425,1364,1488,1634,1577,1458,1500,1512,1493,1479,1460,1449,1370,1345,1323,1291,1208,1174,1149,1133,1064,1053,1105,1150,982,959,921,883,847,790,768,747,713,683,649,623,603,572,561,553,540,524,483,481,468,441,416,412,408,401,392,390,390,382,358,355,345,341,320,286,276,265,264,256,251,244,238,225,225,212,210,205,179,172,171,169,172,176,177,160,151,145,142,137,99,118,127,136,136,137,151,158,162,169,202,202,210,214,222,238,247,256,273,291,294,311,322,326,329,327,333,348,368,387,390,408,455,473,485,497,520,534,575,584,587,635,647,648,656,700,715,730,746,805,837,864,891,958,963,964,963,959,942,959,988,998,1038,1059,1081,1108,1222,1295,1339,1320,1299,1400,1423,1490,1427,1591,1550,1480,1450,1682,1588,1482,1574,1563,1570,1553,1529,1530,1439,1418,1385,1325,1259,1225,1171,1143,1062,1058,1123,1198,1070,1028,965,922,872,805,761,734,680,661,641,614,592,558,556,545,529,513,478,466,446,422,414,406,405,403,393,390,396,391,377,360,345,331,312,284,275,257,252,249,242,232,229,218,239,208,199,192,176,167,165,168,161,162,168,166,154,144,142,140,110,129,141,147,143,140,152,166,172,175,194,205,214,220,225,243,252,260,271,303,309,317,328,336,339,337,341,358,370,390,398,409,459,483,494,502,523,538,554,574,587,603,623,644,665,711,717,734,752,810,836,866,899,982,986,991,996,976,962,970,989,1012,1053,1068,1077,1103,1180,1247,1327,1342,1348,1406,1449,1499,1535,1588,1624,1607,1558,1672,1533,1561,1637,1639,1649,1622,1593,1558,1484,1454,1405,1348,1312,1294,1209,1150,1065,1052,1037,1103,1037,968,929,891,854,795,760,720,654,643,632,610,582,542,539,534,519,498,465,463,449,432,411,403,402,401,395,399,415,446,386,366,343,330,319,282,273,260,253,236,229,225,220,215,206,203,194,187,174,167,158,179,154,153,154,157,152,148,140,139,115,136,165,157,146,143,158,171,178,179,187,204,215,222,226,248,257,267,284,304,314,327,339,349,346,341,343,364,378,427,432,417,469,486,495,506,525,539,559,568,575,605,627,647,669,698,719,731,757,809,833,859,897,1011,1032,1013,999,976,969,986,1027,1048,1060,1075,1094,1112,1180,1218,1300,1373,1378,1439,1490,1548,1577,1559,1593,1629,1660,1701,1623,1583,1690,1730,1705,1676,1623,1561,1492,1449,1420,1361,1277,1242,1182,1139,1071,1054,1013,990,975,903,866,864,844,767,744,714,673,630,615,598,579,539,525,521,515,501,468,457,446,426,407,403,399,395,387,395,449,498,402,387,350,329,317,281,271,263,254,230,221,216,218,211,207,245,226,172,169,162,152,164,142,136,136,144,138,145,138,134,109,142,177,158,147,144,160,171,177,184,189,204,216,225,234,253,267,281,296,311,317,331,349,368,360,351,350,404,397,475,478,433,477,488,497,507,526,541,555,563,573,604,624,649,666,702,717,736,759,816,844,871,892,1027,1032,991,985,981,982,1012,1048,1064,1074,1091,1115,1134,1205,1240,1296,1343,1383,1456,1498,1560,1593,1587,1588,1649,1716,1773,1714,1644,1763,1776,1751,1703,1649,1586,1494,1439,1407,1359,1253,1214,1171,1132,1061,1030,999,960,957,875,833,816,813,748,729,703,686,623,602,590,574,532,514,509,501,491,468,457,444,428,404,403,401,395,381,378,404,425,393,385,352,330,312,281,269,254,253,226,221,209,207,207,202,259,244,169,160,154,142,136,134,127,123,124,127,131,130,123,112,126,157,147,143,143,156,172,175,184,189,201,212,227,238,255,266,279,291,309,323,338,367,374,359,358,355,416,395,443,436,435,481,494,504,510,535,542,550,563,586,616,629,644,677,704,721,753,793,835,862,888,904,975,989,971,975,982,990,1019,1058,1073,1091,1109,1129,1152,1256,1294,1285,1335,1388,1470,1516,1561,1597,1612,1620,1649,1702,1767,1806,1790,1829,1804,1753,1708,1661,1617,1522,1457,1393,1347,1258,1213,1157,1116,1037,995,968,957,895,847,815,788,755,720,716,693,673,622,598,581,557,515,505,502,490,481,457,452,441,434,415,401,399,398,372,357,344,346,368,362,338,319,300,276,264,251,243,229,213,199,198,202,192,196,197,174,149,148,136,132,129,126,116,111,117,118,118,115,104,110,132,142,138,147,158,161,167,180,195,206,212,217,244,288,285,289,297,323,336,354,362,366,362,360,364,362,380,396,427,452,479,506,537,560,613,568,562,562,619,620,620,625,621,711,751,800,847,882,889,884,899,931,946,1017,1025,1010,1040,1029,1120,1104,1116,1135,1157,1196,1234,1267,1311,1338,1387,1506,1552,1617,1644,1674,1672,1678,1707,1698,1835,1844,1859,1763,1713,1670,1632,1590,1499,1476,1444,1353,1218,1148,1093,1058,985,954,914,895,845,813,780,749,757,773,686,658,650,671,600,545,535,513,505,490,477,465,438,435,432,418,406,394,385,374,356,342,335,331,325,316,309,296,282,259,257,249,233,223,200,195,188,191,185,182,160,140,128,127,132,131,115,111,114,156,100,111,110,106,99,105,120,128,140,146,154,160,168,177,189,207,214,217,277,345,292,299,304,335,349,351,362,364,362,363,368,371,391,404,423,448,478,511,583,603,598,557,566,571,627,622,618,620,624,694,740,787,840,898,884,882,901,920,949,1027,1015,1007,1034,1051,1127,1099,1122,1148,1179,1212,1247,1273,1309,1333,1366,1411,1450,1608,1655,1629,1642,1651,1636,1679,1718,1715,1733,1690,1670,1639,1586,1544,1477,1459,1427,1321,1187,1133,1059,1022,957,929,883,861,810,790,756,727,752,769,704,659,643,605,566,535,528,508,495,487,476,463,436,425,428,413,404,384,366,368,347,334,326,320,301,307,296,288,281,257,245,241,231,221,201,190,188,175,173,179,172,147,123,121,128,131,110,107,100,98,98,104,104,101,93,98,119,129,135,145,146,159,168,176,184,206,218,223,289,367,295,305,313,342,354,360,363,356,358,364,371,375,400,413,422,440,470,504,556,556,558,576,570,583,591,612,622,621,631,699,738,792,833,903,883,878,895,910,939,963,977,1003,1024,1052,1082,1085,1130,1149,1182,1217,1267,1309,1341,1332,1325,1323,1426,1597,1621,1604,1624,1627,1615,1646,1683,1656,1611,1639,1625,1608,1558,1490,1451,1413,1390,1317,1165,1120,1075,1005,928,900,861,824,771,762,738,714,707,705,667,644,622,607,567,539,520,497,484,481,470,465,464,426,404,404,385,367,347,358,343,323,309,305,281,292,288,278,273,254,240,234,227,213,210,194,180,165,166,167,175,157,125,116,119,122,104,97,95,88,98,99,99,96,93,99,117,124,133,143,145,155,163,170,181,208,222,233,268,315,296,307,316,352,358,357,363,360,360,363,372,380,401,415,424,434,470,494,507,542,611,610,573,580,604,610,620,631,649,710,739,779,819,876,879,873,882,893,919,937,969,991,1025,1039,1055,1077,1140,1157,1174,1194,1258,1337,1329,1288,1277,1332,1446,1544,1562,1569,1594,1606,1595,1623,1674,1613,1575,1585,1572,1554,1522,1451,1381,1362,1344,1299,1165,1106,1067,994,894,855,836,797,749,739,730,716,699,648,638,624,607,599,570,535,511,493,484,477,468,463,503,462,389,391,365,360,378,366,342,317,294,294,272,282,283,272,266,248,240,230,220,207,205,194,179,159,157,156,161,146,120,115,111,104,97,88,91,89,97,97,95,91,93,97,114,123,127,137,145,151,160,170,182,209,223,242,255,281,295,302,310,353,353,347,351,362,362,366,369,379,400,416,427,438,471,490,514,550,618,594,573,579,606,606,613,631,649,713,723,747,797,847,851,857,865,872,893,920,945,966,1014,1021,1046,1067,1137,1152,1147,1167,1210,1265,1263,1227,1244,1329,1427,1463,1498,1534,1560,1580,1567,1580,1625,1567,1543,1534,1517,1492,1467,1408,1324,1308,1289,1249,1178,1109,1043,983,880,822,808,782,739,725,723,728,686,625,616,595,587,568,552,524,503,490,485,474,466,452,482,474,431,375,357,358,414,390,331,307,286,283,266,269,271,266,259,240,230,220,213,196,196,194,184,161,149,149,146,137,118,113,109,95,89,84,85,83,94,94,92,89,89,96,113,118,121,128,147,151,158,173,189,207,225,242,256,276,286,294,303,336,343,343,349,358,365,372,376,383,400,421,432,445,475,492,518,535,581,569,563,565,582,588,599,611,626,691,702,714,750,798,812,827,845,863,882,904,927,956,988,1011,1032,1048,1115,1127,1114,1127,1146,1183,1204,1200,1214,1278,1346,1396,1449,1503,1527,1538,1536,1527,1566,1568,1523,1490,1464,1440,1418,1373,1288,1258,1227,1190,1131,1083,1020,966,859,807,782,769,706,706,725,699,652,603,585,562,554,522,517,508,493,484,482,477,469,441,430,440,424,353,351,339,360,368,322,314,285,273,258,259,257,259,254,233,223,210,208,183,183,187,175,162,152,145,137,135,127,116,111,101,91,83,81,81,89,90,91,90,92,102,117,120,125,128,147,156,162,173,189,209,220,233,252,271,282,295,305,332,339,345,349,354,363,373,387,395,405,428,441,453,481,504,532,565,558,559,555,551,558,584,597,606,615,663,680,689,715,763,781,802,824,855,875,888,906,932,969,998,1016,1034,1090,1095,1088,1065,1111,1140,1162,1181,1193,1256,1306,1363,1411,1466,1484,1490,1500,1481,1532,1554,1502,1442,1398,1379,1359,1325,1247,1220,1190,1165,1087,1046,998,946,836,774,746,749,692,678,708,655,622,579,564,532,516,499,498,496,483,478,478,475,469,436,416,399,372,336,337,326,312,317,321,316,280,266,254,248,247,250,249,234,225,212,203,184,173,170,154,151,146,141,125,134,126,119,114,109,97,91,84,80,87,87,89,88,99,106,114,121,127,130,148,159,165,173,190,217,220,231,245,268,282,301,312,332,337,342,347,351,362,375,393,409,418,433,454,465,496,513,545,563,571,555,552,552,558,589,601,606,619,655,671,688,713,759,781,796,806,854,870,881,895,912,961,980,1002,1025,1068,1073,1061,1031,1092,1108,1120,1146,1172,1247,1296,1336,1369,1399,1405,1434,1448,1411,1479,1475,1452,1395,1344,1319,1291,1256,1193,1177,1150,1124,1056,1007,961,914,812,741,717,723,691,657,669,651,609,556,546,510,492,485,484,484,476,469,480,461,449,439,415,397,357,324,317,311,305,295,308,295,269,255,250,240,238,239,240,225,218,211,196,184,173,159,146,147,135,132,120,122,114,114,111,109,101,93,83,77,87,87,86,85,105,106,112,118,125,131,153,161,169,179,198,222,226,237,241,263,281,296,306,326,342,354,370,355,363,374,396,417,430,432,451,468,511,528,545,568,563,548,546,550,562,582,591,615,622,659,678,696,718,766,785,790,797,850,858,869,887,907,949,971,994,1015,1053,1053,1033,1025,1055,1073,1089,1113,1146,1235,1283,1293,1312,1327,1344,1383,1391,1343,1411,1403,1392,1330,1299,1259,1222,1191,1138,1123,1093,1058,998,961,916,870,780,718,684,680,657,643,629,632,604,540,518,482,501,468,475,478,474,455,481,486,446,432,409,411,377,334,305,299,292,288,278,267,254,246,240,234,230,230,224,210,207,193,185,176,170,153,136,143,131,127,120,104,109,110,110,110,96,90,81,80,78,85,85,84,111,107,111,113,120,128,151,159,168,182,197,217,231,240,246,267,279,290,296,309,320,382,432,348,358,368,388,409,429,426,434,459,500,516,522,560,544,541,540,543,555,574,581,629,637,656,671,691,716,790,824,832,811,832,844,861,880,897,937,964,980,996,1047,1038,1014,1020,1027,1054,1070,1081,1116,1200,1238,1234,1241,1284,1318,1340,1338,1288,1331,1334,1325,1239,1224,1189,1156,1132,1078,1061,1037,1007,935,913,882,846,736,687,643,630,625,620,610,602,583,523,497,456,496,451,464,468,454,447,464,465,422,410,396,379,367,339,291,288,283,278,262,248,240,237,232,227,216,217,211,203,195,182,176,169,163,152,125,130,126,122,116,102,109,108,106,108,94,94,90,86,74,78,84,82,118,110,109,109,119,135,151,155,163,177,190,213,226,238,246,269,279,291,295,306,305,339,387,356,359,366,380,395,414,422,436,458,483,498,508,525,535,535,538,546,557,578,598,637,639,649,668,684,705,789,835,840,803,813,834,851,870,890,926,939,969,980,1034,1014,1003,1006,1017,1039,1042,1053,1084,1147,1172,1179,1199,1254,1282,1287,1275,1236,1265,1271,1256,1163,1130,1112,1094,1074,1025,997,978,959,889,865,843,816,695,649,614,583,592,590,600,586,556,502,476,446,442,427,427,430,425,423,406,388,374,420,376,339,332,313,282,275,271,262,251,234,225,221,216,207,196,202,199,196,186,174,167,158,155,143,116,120,118,118,115,110,103,105,104,106,93,96,96,83,72,74,79,77,118,116,110,113,130,154,146,156,164,177,187,215,225,236,243,267,279,290,296,311,309,310,327,429,401,366,378,391,407,422,444,455,479,487,502,515,521,530,536,553,563,583,595,619,623,640,668,679,697,755,767,775,778,793,811,834,860,882,909,912,943,958,999,982,981,990,1009,1020,1019,1034,1055,1103,1125,1141,1173,1224,1226,1227,1212,1185,1209,1211,1187,1104,1070,1050,1026,1015,990,956,927,905,846,815,793,766,654,610,586,555,530,550,563,548,521,479,453,435,412,396,405,404,409,397,376,358,351,396,340,322,309,293,273,267,256,245,227,227,208,203,199,195,186,184,188,183,178,169,159,148,145,132,112,119,115,115,114,105,93,100,104,104,97,95,99,109,78,73,74,73,121,121,113,119,139,151,141,157,168,177,185,215,224,235,242,269,280,292,305,317,324,332,336,426,405,378,384,397,408,422,438,450,482,513,498,505,511,523,532,545,555,590,617,610,615,639,654,669,688,723,731,745,760,781,797,821,839,862,892,899,913,930,961,958,959,975,986,988,996,1018,1031,1074,1092,1116,1150,1186,1172,1165,1163,1135,1149,1137,1114,1046,1019,991,967,963,958,922,891,864,812,789,744,716,606,553,538,539,471,500,508,508,487,454,434,419,407,379,385,386,395,379,366,354,344,332,309,295,284,273,251,255,249,237,206,207,194,195,193,191,179,172,176,177,171,166,162,138,134,126,115,116,113,112,108,104,89,95,102,102,104,106,115,173,82,76,71,69,124,119,118,126,145,150,147,159,169,179,187,206,218,232,239,265,276,300,315,322,332,344,335,368,383,385,391,403,410,420,430,439,468,504,485,493,501,506,519,540,555,617,670,647,612,642,646,655,675,707,720,730,738,776,797,807,819,846,871,881,897,909,941,935,936,944,960,956,973,1004,1016,1045,1068,1100,1136,1131,1126,1111,1117,1080,1070,1067,1041,987,951,928,917,908,904,877,838,807,775,752,695,662,522,475,466,482,423,444,461,472,463,430,416,404,388,370,366,368,370,363,350,343,331,313,295,286,270,254,233,233,232,224,203,192,190,186,185,181,177,170,162,168,160,155,154,138,127,121,117,104,104,107,107,103,88,86,89,93,103,111,118,165,75,72,69,70,122,116,130,135,142,147,152,162,167,179,192,219,228,230,246,264,281,302,318,376,390,355,345,354,372,382,395,400,410,418,424,431,447,461,470,476,492,494,509,534,568,636,674,652,616,633,634,643,667,695,698,707,716,763,778,784,796,817,855,872,881,886,913,915,910,915,927,928,947,991,1002,1018,1051,1067,1093,1072,1069,1072,1084,1059,1009,984,976,926,894,866,863,873,846,839,805,769,730,699,659,622,468,432,407,407,388,406,432,438,437,416,396,392,375,365,358,354,346,350,340,329,315,307,286,280,270,259,225,217,211,206,191,184,189,182,180,185,175,167,159,154,151,143,140,131,123,119,107,97,90,98,103,101,81,84,86,88,94,103,122,102,74,69,62,66,114,118,137,140,140,147,152,163,170,178,188,223,232,232,243,260,283,294,304,388,371,353,343,358,368,381,390,404,410,411,415,425,442,450,462,468,482,493,501,514,560,618,632,629,626,612,615,626,647,675,676,678,694,732,748,767,774,788,858,880,858,865,877,874,878,896,894,899,921,963,980,996,1017,1029,1033,1015,1016,1027,1054,1034,997,932,899,865,830,806,800,829,806,812,784,752,690,667,630,600,466,400,380,365,359,372,382,391,432,380,369,365,365,355,349,343,332,319,310,307,299,292,281,274,267,256,239,227,203,195,174,171,183,177,165,170,158,158,148,145,143,135,127,122,115,111,101,90,84,85,91,95,75,75,80,82,115,101,96,83,73,69,57,58,108,117,132,136,137,142,149,160,168,173,185,218,225,232,235,257,272,278,285,311,322,332,323,348,372,390,425,434,394,403,410,419,437,446,457,462,470,474,483,499,533,581,595,600,607,594,598,604,621,654,661,663,672,701,725,745,751,763,830,831,820,833,838,828,836,851,859,882,902,936,946,973,980,986,977,976,980,983,1003,970,938,897,841,806,776,749,740,739,758,768,764,717,668,638,606,569,502,393,359,345,343,347,348,347,368,337,342,335,338,337,331,327,322,295,296,295,283,277,280,273,267,256,230,225,206,191,162,156,173,174,157,150,144,141,136,138,132,124,116,108,107,101,95,79,78,74,80,85,72,66,64,78,153,147,87,71,69,64,57,54,110,117,124,131,135,137,152,158,164,170,182,212,217,225,232,247,255,265,270,296,302,305,307,332,354,356,345,348,372,383,390,395,447,448,435,443,447,443,450,466,484,517,525,541,544,551,555,571,598,609,613,626,635,652,657,684,723,747,751,752,761,770,774,781,779,781,813,833,848,863,880,904,894,897,900,882,889,889,888,876,852,809,777,717,702,670,652,644,647,646,669,666,642,603,544,529,417,383,355,325,289,303,314,314,302,295,291,292,293,308,304,302,296,267,278,268,259,255,258,263,244,235,216,202,188,188,170,154,155,160,145,137,136,134,123,121,112,113,107,94,89,89,86,72,71,69,62,66,68,58,60,75,55,58,49,52,59,57,55,46,109,114,124,130,133,144,154,162,167,176,185,208,214,222,226,251,252,257,261,283,284,288,293,307,318,327,335,344,363,371,382,385,403,461,426,428,429,429,437,443,447,480,498,514,517,527,527,555,576,589,595,602,617,629,640,683,707,717,725,733,738,750,759,763,754,752,778,800,813,834,843,876,863,860,869,844,833,842,843,827,824,782,745,705,688,660,621,610,613,587,607,641,594,548,511,494,403,361,329,310,282,285,301,295,293,286,274,273,269,286,290,286,284,254,265,259,245,248,243,240,227,227,205,195,187,176,174,162,145,135,137,123,124,127,123,102,100,103,102,92,89,82,75,72,63,63,59,58,60,58,43,44,41,45,43,45,54,54,51,46,110,114,127,134,143,148,154,157,167,174,181,201,209,214,225,287,242,247,257,268,271,270,270,295,306,316,324,331,345,359,367,373,374,412,412,414,413,415,416,426,431,459,477,491,487,494,508,541,558,577,582,588,592,613,629,665,682,682,700,713,721,726,738,726,709,731,745,761,772,786,806,840,837,828,826,805,793,798,813,797,794,743,716,692,660,646,610,586,576,558,560,575,539,528,496,475,393,341,311,289,279,267,278,284,284,269,253,246,241,254,267,265,265,256,249,239,233,233,227,229,224,209,194,184,192,179,172,163,140,134,124,112,111,118,117,95,93,95,96,86,81,78,69,67,60,56,54,49,55,53,42,32,32,40,40,36,36,48,48,45,113,117,131,140,147,148,152,152,163,171,174,192,197,199,230,272,231,243,249,252,257,257,263,288,298,305,308,313,336,344,350,360,371,383,396,401,395,399,399,410,421,448,461,467,472,480,510,529,542,564,560,567,566,591,606,623,639,654,702,706,702,693,685,677,694,715,720,735,741,750,769,812,804,805,794,771,764,773,788,760,742,702,686,669,639,633,617,573,535,529,527,515,496,485,469,451,391,345,300,280,258,252,252,263,257,231,224,225,226,234,247,237,242,249,231,227,223,211,211,214,219,210,181,171,171,172,157,153,133,128,123,112,106,105,104,96,90,88,84,79,73,70,63,63,56,51,48,42,48,46,45,34,20,23,36,27,30,45,46,45,108,110,137,140,143,145,148,151,156,162,169,177,182,184,189,201,217,233,241,245,249,251,256,275,283,296,297,303,321,326,335,351,385,384,410,425,379,382,386,405,416,437,443,449,461,472,501,511,527,536,536,546,549,568,582,605,628,641,714,684,663,662,641,666,672,680,699,713,710,720,730,775,767,766,757,743,728,727,732,729,695,668,660,648,628,612,609,575,505,504,494,481,458,445,431,427,342,332,303,273,229,229,222,224,228,209,206,214,217,213,226,225,231,229,213,216,214,207,198,198,208,207,171,165,153,156,144,142,133,126,126,121,105,101,98,91,88,84,83,74,70,64,59,52,52,46,44,39,43,42,41,31,19,12,25,16,29,40,42,42,106,108,131,134,138,144,148,153,153,149,154,166,172,174,177,198,206,217,223,239,240,241,256,273,274,284,291,290,300,320,335,344,429,431,389,398,371,373,379,394,405,431,430,438,446,469,481,492,514,518,522,526,551,553,574,592,609,647,642,631,618,629,620,665,650,642,677,681,677,682,696,726,734,722,715,702,679,715,695,699,672,645,631,633,592,598,582,542,490,483,459,452,413,409,402,387,326,302,278,269,217,209,203,209,214,207,201,206,206,193,207,216,230,234,217,199,200,197,186,184,193,191,163,161,148,141,142,140,139,126,118,122,107,98,94,125,86,81,78,66,65,63,57,47,47,46,39,37,37,36,35,27,19,5,4,6,14,23,30,30,103,108,121,127,131,143,143,145,141,139,139,161,165,169,176,191,196,206,210,230,234,232,257,272,268,273,278,273,290,304,314,321,376,388,356,356,358,367,373,383,387,421,420,430,436,463,476,488,498,508,501,544,583,541,566,582,580,593,595,606,597,608,599,628,629,618,637,648,641,644,663,682,693,682,669,658,682,703,668,660,641,617,609,581,558,555,546,522,486,472,452,428,392,377,365,348,314,294,270,250,233,202,193,203,204,201,192,194,194,186,199,208,222,225,224,187,185,182,179,172,178,177,161,152,141,128,129,139,132,121,112,114,99,95,91,98,76,76,71,58,54,61,56,46,39,42,36,32,29,28,26,27,11,3,1,11,1,9,13,10,93,101,116,120,123,133,135,134,134,139,143,154,162,167,170,185,195,203,207,220,224,222,248,255,259,274,271,263,277,291,298,302,323,339,349,352,345,356,360,368,378,402,408,418,425,450,480,479,481,492,493,518,540,524,546,558,561,547,574,582,581,583,581,594,607,597,592,611,611,603,614,641,651,639,631,627,649,654,629,616,590,569,578,537,529,498,490,474,528,473,443,427,372,351,334,320,284,264,249,230,225,196,183,190,193,193,184,187,188,183,191,195,200,187,174,169,167,162,170,159,165,171,151,152,164,136,124,133,116,110,111,106,88,90,88,72,72,70,66,58,48,47,46,39,33,31,25,25,22,23,15,16,6,4,5,3,2,2,4,1,96,99,111,112,119,130,127,133,137,141,142,151,158,164,169,186,188,194,201,206,205,206,229,235,246,257,253,251,267,281,284,288,315,322,327,333,332,343,347,358,367,380,394,402,416,442,493,464,460,469,478,495,505,497,513,532,537,528,553,560,560,559,560,569,567,562,566,579,579,565,570,597,606,605,593,597,605,604,587,572,549,518,528,519,496,472,470,451,530,459,423,417,367,338,316,299,264,244,227,211,212,187,175,181,183,185,178,176,169,178,178,180,168,168,147,154,152,143,149,149,158,157,141,157,182,151,115,109,107,98,110,108,101,83,80,71,72,71,66,58,49,41,38,35,33,30,24,19,18,18,13,9,0,3,0,0,0,0,0,0,102,100,108,107,114,119,128,140,140,141,144,151,156,161,163,182,182,189,195,198,197,196,205,222,221,226,241,246,257,261,264,272,299,305,314,316,325,333,340,346,351,364,375,380,399,426,445,433,445,458,458,471,467,475,485,503,500,492,528,545,538,544,540,535,525,511,542,542,548,530,530,555,557,552,550,564,563,547,540,521,514,487,475,482,469,464,450,433,454,432,410,388,355,337,313,297,255,236,215,205,191,193,191,168,171,176,172,169,163,173,168,164,155,159,155,143,139,131,133,136,148,151,134,145,156,136,103,97,98,99,108,106,103,78,72,66,68,63,61,54,48,37,34,30,32,27,24,19,13,9,8,6,2,0,0,0,0,0,0,0,94,93,104,105,105,109,129,141,140,142,144,143,151,158,160,172,175,182,188,191,193,200,203,211,214,228,229,241,251,255,258,263,283,290,299,304,314,320,328,330,333,352,355,357,376,384,409,412,425,439,438,436,437,455,454,456,453,445,475,502,511,517,514,507,494,473,503,506,517,492,492,516,523,507,505,518,524,516,506,493,472,456,446,443,444,448,427,409,399,412,391,358,330,317,295,280,245,231,215,198,177,229,226,157,162,168,167,165,163,156,153,146,142,145,153,140,124,126,122,122,127,138,121,113,110,94,93,90,85,88,100,96,85,75,68,59,58,58,56,44,42,36,29,24,23,19,18,17,9,19,0,0,0,0,0,0,0,0,0,0,86,92,102,104,103,107,131,132,131,131,132,134,141,154,156,163,170,176,181,182,186,199,198,201,218,216,215,232,237,247,252,257,271,276,279,288,300,302,305,310,320,333,332,330,345,369,383,394,401,415,415,410,411,425,425,422,422,415,426,434,466,477,472,468,468,452,463,475,476,455,462,483,489,472,466,472,476,472,464,467,448,429,426,425,419,419,400,381,373,382,364,335,299,288,273,262,237,227,206,190,172,224,204,152,160,155,160,158,157,146,147,137,130,129,137,134,113,120,109,111,113,117,105,85,74,77,86,83,78,78,82,83,78,71,63,52,47,48,49,35,36,34,31,21,19,15,12,11,14,2,87,1,0,0,0,0,0,0,0,0,84,91,100,104,105,109,128,122,116,116,120,127,135,144,148,159,168,169,176,178,179,185,188,199,209,207,215,223,230,223,249,254,261,267,264,274,277,282,287,295,305,318,314,316,332,369,375,379,377,388,400,389,386,395,395,399,400,394,399,405,428,438,431,438,440,432,429,452,438,426,433,441,441,432,432,439,440,433,430,434,432,416,411,405,393,383,368,355,346,347,337,306,273,258,253,249,234,222,200,189,174,182,166,150,154,150,153,148,150,139,136,129,121,111,118,115,103,107,98,99,99,98,88,75,73,70,78,73,71,72,67,71,73,61,57,46,41,39,46,33,32,28,27,20,18,15,10,7,70,0,0,0,0,0,0,0,0,0,0,0,85,91,99,101,103,110,114,114,108,110,116,119,131,144,142,161,175,181,205,177,176,181,183,199,196,206,213,212,225,227,244,246,248,253,253,263,262,268,280,285,288,301,304,307,320,346,354,351,351,364,367,363,359,367,364,371,372,376,372,383,393,407,401,410,404,397,392,415,407,400,402,390,392,402,404,410,414,404,408,419,420,413,403,380,364,364,351,338,325,319,307,280,258,241,238,236,222,214,202,190,172,168,157,139,142,141,149,139,144,131,126,121,111,98,98,89,91,91,90,92,85,83,70,65,60,60,68,64,67,66,59,60,64,53,51,42,35,34,38,36,33,28,21,18,14,13,5,4,71,0,0,0,0,0,0,0,0,0,0,0,90,92,96,95,98,103,101,102,103,110,116,114,126,132,134,163,183,196,228,179,174,177,179,195,194,197,207,206,225,237,235,228,237,241,240,249,258,266,275,274,276,286,287,299,312,315,317,318,319,341,342,338,334,339,341,345,348,345,347,353,361,375,371,376,372,357,358,378,381,374,375,356,363,381,380,387,387,384,384,407,411,405,393,356,343,339,333,323,310,302,294,275,247,229,229,227,216,211,194,186,168,167,205,196,144,129,141,135,137,121,116,112,100,81,88,77,82,80,78,81,77,69,62,58,52,53,61,60,64,64,51,52,53,47,45,36,30,25,22,28,31,29,17,13,10,7,1,2,0,0,0,0,0,0,0,0,0,0,0,0,90,90,92,91,89,88,90,93,101,109,110,116,122,123,129,159,173,189,207,185,178,172,177,188,187,195,199,197,218,220,227,216,228,226,228,235,253,262,268,267,268,278,277,294,311,293,300,300,291,305,311,307,301,311,316,318,320,320,327,321,318,339,336,333,339,331,331,355,353,344,348,338,357,364,356,362,359,366,372,395,389,381,369,334,327,322,321,310,287,286,282,260,233,213,214,218,216,221,185,178,165,172,246,238,151,128,132,136,128,111,106,100,91,64,71,63,70,67,66,65,69,61,59,50,47,55,61,59,52,57,47,50,44,42,39,28,25,20,15,21,21,21,16,10,9,3,6,0,0,0,0,0,0,0,0,0,0,0,0,0,80,89,88,87,78,75,82,88,99,102,103,113,114,116,123,147,157,178,190,187,179,171,169,182,185,194,196,183,205,211,211,211,218,214,214,219,238,247,254,259,260,273,271,283,294,278,285,288,277,271,278,272,270,282,288,284,294,302,305,299,287,290,289,289,288,290,306,328,325,308,317,320,341,346,339,335,336,345,354,367,364,346,327,308,308,307,297,296,269,262,261,250,216,196,189,202,201,198,172,171,154,161,189,179,143,121,123,138,115,98,97,95,86,55,49,46,52,57,55,54,61,57,53,40,45,50,55,55,43,45,42,42,39,38,35,19,14,14,13,14,11,6,8,10,7,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,71,80,75,71,69,73,78,84,91,92,93,104,110,115,119,127,142,155,151,158,150,144,150,170,183,182,170,169,192,193,195,196,195,190,194,196,212,222,232,242,253,261,271,277,256,245,236,237,244,226,223,229,235,235,240,245,247,256,261,260,248,239,225,225,229,222,253,269,258,271,271,286,291,287,290,295,306,313,327,351,333,312,276,265,258,260,250,242,236,217,202,209,184,170,164,167,149,139,132,124,129,140,140,133,129,113,100,85,84,81,64,69,73,52,37,34,34,32,30,29,29,26,26,24,27,34,34,30,35,36,31,30,32,32,29,6,4,1,3,2,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,63,73,72,64,65,68,74,78,81,81,88,104,107,110,113,123,133,136,138,143,134,134,147,160,173,174,160,152,176,184,189,191,190,182,178,184,209,215,223,225,246,251,266,280,230,223,220,218,227,209,209,225,226,225,225,229,229,240,246,246,235,220,203,211,211,211,232,231,236,256,254,271,271,270,273,287,294,293,282,277,263,285,253,233,228,234,231,232,210,203,191,189,162,148,149,152,140,130,121,114,119,126,119,123,120,106,92,84,75,71,56,57,59,52,39,27,29,23,13,8,9,16,23,19,20,23,28,28,34,32,26,27,26,19,6,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,60,65,61,59,59,61,69,72,73,76,88,96,97,102,108,120,122,122,127,131,124,134,140,152,163,153,142,141,163,176,181,185,188,185,172,175,195,203,205,209,227,235,240,255,241,189,203,202,211,188,197,216,210,209,209,213,207,219,234,235,230,212,190,195,192,189,205,214,225,237,241,260,255,259,269,285,286,280,268,240,229,228,225,205,204,206,207,176,164,175,183,172,148,135,135,138,126,113,112,110,110,107,115,134,120,89,79,76,67,62,46,43,46,40,39,20,21,19,6,2,2,12,14,15,16,9,15,20,21,30,23,13,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,58,59,57,54,56,55,65,68,69,75,84,89,92,97,101,110,108,113,117,120,122,134,134,137,137,128,128,134,159,172,175,180,187,178,171,174,181,191,192,195,202,216,220,208,201,169,184,195,202,170,184,201,194,190,194,190,184,189,221,228,221,201,175,176,177,172,190,207,217,219,223,239,247,254,277,297,290,280,266,248,223,208,205,184,185,178,155,117,133,122,151,158,134,129,119,117,106,102,105,102,103,92,107,122,110,72,69,69,62,56,42,37,37,31,26,13,14,13,7,2,1,5,4,4,9,4,0,5,15,0,1,4,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,53,54,54,52,54,51,61,62,67,70,78,88,91,94,94,99,100,107,108,114,125,130,134,129,120,119,120,130,158,170,175,174,177,168,161,165,178,184,185,178,179,194,203,182,168,164,170,186,190,159,179,187,178,164,165,165,170,172,207,209,209,195,166,170,168,163,173,190,200,196,199,194,224,256,285,350,352,292,249,225,206,199,193,175,168,160,132,121,115,97,102,111,111,115,107,104,97,98,98,95,94,90,85,90,83,64,60,61,54,42,37,35,26,16,10,5,2,2,0,2,2,1,0,1,4,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,49,54,54,56,52,54,55,61,67,70,71,87,89,88,91,86,95,101,105,115,122,122,125,125,121,118,122,132,154,163,160,163,167,159,154,157,165,170,169,168,165,164,170,165,152,150,156,168,183,148,166,168,159,147,143,152,157,165,189,173,185,191,164,152,155,147,168,168,175,179,182,179,209,232,253,343,346,288,243,208,193,188,184,162,154,154,129,113,96,93,88,83,99,103,103,101,94,92,94,91,83,84,61,55,56,53,53,51,43,33,34,31,20,5,5,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,48,51,55,55,52,53,53,56,63,67,69,81,83,82,83,81,90,96,98,106,111,113,112,120,117,119,126,132,140,143,144,156,158,151,149,154,152,156,158,160,158,145,139,147,136,134,139,145,159,138,152,145,143,137,136,142,146,145,160,163,164,168,157,139,130,133,162,147,156,161,159,175,206,214,217,263,248,236,222,192,182,177,173,143,136,139,111,94,90,88,89,79,94,100,99,97,91,87,89,85,71,64,49,46,48,44,43,41,40,32,33,27,22,3,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,44,45,51,49,47,48,48,54,58,58,65,77,78,77,77,80,87,89,91,102,100,100,100,110,111,120,125,127,126,126,135,137,132,131,135,161,149,141,152,150,146,136,125,123,111,129,132,134,139,134,142,133,134,126,130,129,131,131,138,147,149,134,142,133,117,124,136,133,136,141,138,185,200,202,201,206,196,189,189,174,167,165,155,125,115,109,94,92,86,86,85,72,86,94,96,95,89,86,81,74,57,47,43,46,38,39,33,33,38,30,26,25,21,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,42,45,48,46,45,44,44,49,53,53,55,76,77,73,74,74,80,80,91,98,99,94,93,99,113,116,116,111,112,119,130,131,133,148,157,174,153,132,129,131,129,107,108,106,98,119,125,125,122,130,136,127,126,122,123,119,117,114,135,121,129,121,130,116,106,104,119,119,121,123,135,193,197,175,173,175,178,169,163,151,151,155,142,117,92,88,87,95,83,83,83,74,77,84,88,89,85,79,75,65,54,46,41,35,25,32,30,31,29,27,40,29,19,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,39,42,42,41,40,40,42,43,51,51,51,75,69,69,71,71,76,76,82,94,93,85,83,94,104,99,95,92,96,120,130,148,184,215,199,193,180,156,109,117,117,88,92,92,88,109,111,110,102,123,118,117,126,118,118,106,105,98,116,112,111,112,122,105,94,94,102,103,104,102,130,155,159,138,139,148,147,149,145,133,137,137,131,110,96,87,78,88,80,78,77,74,74,80,82,84,80,78,74,60,56,46,41,36,22,27,26,26,19,43,52,30,4,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,35,38,37,36,37,40,40,43,48,48,49,69,61,65,63,72,71,70,76,87,79,74,75,78,91,81,77,84,92,137,144,167,247,293,254,215,124,150,99,101,103,86,82,63,73,95,98,88,82,112,94,99,113,113,111,96,94,95,94,104,104,110,111,97,92,87,86,85,83,82,98,106,112,116,114,126,126,121,128,119,121,119,116,120,80,64,78,68,71,76,72,69,68,77,77,77,77,79,71,53,50,49,37,31,24,24,22,20,15,26,24,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,38,36,30,35,39,37,39,41,42,41,46,46,52,55,59,70,65,58,53,74,67,59,62,50,60,66,63,59,80,120,137,194,182,203,176,102,70,85,74,84,83,67,53,51,60,69,83,60,75,89,84,85,86,101,97,83,77,76,68,76,90,91,92,89,80,80,77,74,66,65,75,85,86,86,90,96,91,84,99,88,84,84,92,87,50,57,57,64,51,68,65,64,54,60,70,63,69,63,53,47,40,39,34,33,24,18,18,17,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,48,42,33,33,37,37,36,38,39,39,39,41,45,49,56,66,60,68,71,63,61,51,45,42,49,44,48,53,121,118,115,157,103,100,87,53,54,64,70,70,76,49,33,47,53,65,62,40,55,73,76,72,81,91,87,76,71,67,57,63,72,73,74,78,72,75,71,70,59,59,70,74,77,76,77,82,77,73,72,64,58,67,90,97,64,63,54,50,46,68,64,64,50,55,56,52,53,38,30,37,37,33,30,28,21,14,17,13,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,53,56,44,39,36,37,35,37,37,34,30,35,39,47,51,58,78,121,156,52,52,45,38,39,42,30,43,72,169,106,98,111,85,54,37,41,52,65,67,59,58,33,49,58,38,39,38,39,28,52,58,57,65,83,73,66,60,56,49,60,61,59,64,63,63,67,61,56,44,48,63,68,72,71,73,77,74,65,56,54,57,65,90,124,84,75,89,67,35,44,53,48,39,43,41,25,28,19,13,31,34,34,24,24,15,11,15,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,66,72,55,42,35,37,34,36,34,42,73,36,34,43,46,69,181,253,259,38,34,46,23,26,29,16,33,92,173,116,89,76,57,38,29,46,49,52,53,44,37,30,25,22,28,27,9,0,4,33,44,49,50,59,54,48,36,39,54,57,55,52,53,54,55,56,54,47,39,36,40,58,64,61,63,70,65,50,52,46,15,59,0,58,80,97,132,96,49,32,20,31,23,0,0,0,13,6,9,26,29,29,18,13,27,12,0,124,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,82,102,71,42,33,35,33,35,34,68,87,46,24,34,40,88,283,378,279,0,31,0,53,8,14,9,18,56,112,123,75,49,32,26,37,47,46,39,37,13,23,14,89,33,4,21,11,0,0,29,39,47,47,34,23,33,55,0,13,20,49,52,41,48,53,49,52,44,38,32,25,46,48,50,51,47,37,26,0,0,445,61,1017,25,36,64,11,27,84,30,2,19,20,0,1,6,5,4,13,12,24,22,18,6,18,0,63,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,105,158,85,46,32,31,32,34,33,40,25,30,21,27,30,58,185,295,16,81,0,9,6,7,9,10,8,22,94,112,55,15,18,15,34,44,36,40,16,51,43,7,2,1,13,10,9,10,13,26,31,42,36,6,54,0,0,114,12,20,26,46,37,45,46,41,40,36,31,27,28,37,35,46,43,26,15,24,83,8,0,0,0,7,17,7,153,19,18,3,4,7,14,32,23,14,7,8,10,12,15,14,13,0,39,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,107,136,74,39,31,29,31,34,32,23,12,18,20,19,20,25,57,40,135,0,6,3,3,3,6,6,0,15,91,54,15,2,13,9,21,35,20,30,42,0,0,0,0,0,5,3,3,3,6,10,10,19,16,13,6,0,0,1,0,0,0,47,30,35,34,32,31,23,26,20,25,24,25,32,24,15,12,3,0,3,0,0,0,0,0,0,0,3,0,0,16,6,0,20,13,7,3,4,5,7,12,9,1,18,18,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,37,38,26,25,25,26,24,25,26,19,14,10,9,5,4,3,7,0,15,6,3,1,0,0,0,0,0,2,8,12,15,17,5,3,4,2,7,4,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,6,10,14,13,18,21,25,13,10,9,6,5,8,11,8,9,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,8,17,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,22,24,24,21,23,24,21,23,23,17,9,7,7,3,2,5,6,7,2,0,0,0,0,0,0,0,0,0,0,2,4,5,2,2,5,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4,9,8,9,16,14,6,1,7,3,1,1,2,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,42,71,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,21,20,19,20,20,22,21,20,18,16,9,6,3,4,5,4,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,6,4,6,3,3,1,6,6,5,4,3,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4,11,0,0,0,0,0,0,0,9,17,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,14,12,15,19,21,23,23,21,14,12,8,2,5,5,3,2,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,2,2,2,1,2,0,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,13,2,0,0,0,0,0,0,0,12,29,9,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10,10,17,19,20,23,25,20,16,11,8,5,4,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,8,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,10,13,15,16,17,23,20,18,15,12,7,8,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,8,11,16,16,20,23,16,14,13,10,5,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,46,53,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,7,12,13,17,19,19,16,11,12,10,9,3,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,20,29,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,8,7,7,12,17,16,17,12,11,9,7,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,39,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,3,3,9,14,14,13,14,11,8,6,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,2,5,9,9,11,9,11,11,12,10,1,0,0,0,0,0,0,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4,9,11,10,8,16,21,29,19,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,6,10,9,8,19,28,31,22,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,6,6,6,8,11,14,31,50,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4,4,5,5,2,5,0,24,53,11,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,6,4,4,1,16,16,15,47,21,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,11,2,4,0,14,14,13,5,20,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,3,6,6,6,5,0,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,2,2,2,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,3,8,8,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,11,14,14,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,4,7,15,13,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,4,5,5,9,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4,5,5,0,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,3,4,4,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,3,3,2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]};function mi(i,t=!1){const e=i[0].index!==null,n=new Set(Object.keys(i[0].attributes)),s=new Set(Object.keys(i[0].morphAttributes)),r={},o={},a=i[0].morphTargetsRelative,l=new _e;let c=0;for(let h=0;h<i.length;++h){const f=i[h];let u=0;if(e!==(f.index!==null))return console.error("THREE.BufferGeometryUtils: .mergeGeometries() failed with geometry at index "+h+". All geometries must have compatible attributes; make sure index attribute exists among all geometries, or in none of them."),null;for(const d in f.attributes){if(!n.has(d))return console.error("THREE.BufferGeometryUtils: .mergeGeometries() failed with geometry at index "+h+'. All geometries must have compatible attributes; make sure "'+d+'" attribute exists among all geometries, or in none of them.'),null;r[d]===void 0&&(r[d]=[]),r[d].push(f.attributes[d]),u++}if(u!==n.size)return console.error("THREE.BufferGeometryUtils: .mergeGeometries() failed with geometry at index "+h+". Make sure all geometries have the same number of attributes."),null;if(a!==f.morphTargetsRelative)return console.error("THREE.BufferGeometryUtils: .mergeGeometries() failed with geometry at index "+h+". .morphTargetsRelative must be consistent throughout all geometries."),null;for(const d in f.morphAttributes){if(!s.has(d))return console.error("THREE.BufferGeometryUtils: .mergeGeometries() failed with geometry at index "+h+".  .morphAttributes must be consistent throughout all geometries."),null;o[d]===void 0&&(o[d]=[]),o[d].push(f.morphAttributes[d])}if(t){let d;if(e)d=f.index.count;else if(f.attributes.position!==void 0)d=f.attributes.position.count;else return console.error("THREE.BufferGeometryUtils: .mergeGeometries() failed with geometry at index "+h+". The geometry must have either an index or a position attribute"),null;l.addGroup(c,d,h),c+=d}}if(e){let h=0;const f=[];for(let u=0;u<i.length;++u){const d=i[u].index;for(let g=0;g<d.count;++g)f.push(d.getX(g)+h);h+=i[u].attributes.position.count}l.setIndex(f)}for(const h in r){const f=Cc(r[h]);if(!f)return console.error("THREE.BufferGeometryUtils: .mergeGeometries() failed while trying to merge the "+h+" attribute."),null;l.setAttribute(h,f)}for(const h in o){const f=o[h][0].length;if(f===0)break;l.morphAttributes=l.morphAttributes||{},l.morphAttributes[h]=[];for(let u=0;u<f;++u){const d=[];for(let x=0;x<o[h].length;++x)d.push(o[h][x][u]);const g=Cc(d);if(!g)return console.error("THREE.BufferGeometryUtils: .mergeGeometries() failed while trying to merge the "+h+" morphAttribute."),null;l.morphAttributes[h].push(g)}}return l}function Cc(i){let t,e,n,s=-1,r=0;for(let c=0;c<i.length;++c){const h=i[c];if(t===void 0&&(t=h.array.constructor),t!==h.array.constructor)return console.error("THREE.BufferGeometryUtils: .mergeAttributes() failed. BufferAttribute.array must be of consistent array types across matching attributes."),null;if(e===void 0&&(e=h.itemSize),e!==h.itemSize)return console.error("THREE.BufferGeometryUtils: .mergeAttributes() failed. BufferAttribute.itemSize must be consistent across matching attributes."),null;if(n===void 0&&(n=h.normalized),n!==h.normalized)return console.error("THREE.BufferGeometryUtils: .mergeAttributes() failed. BufferAttribute.normalized must be consistent across matching attributes."),null;if(s===-1&&(s=h.gpuType),s!==h.gpuType)return console.error("THREE.BufferGeometryUtils: .mergeAttributes() failed. BufferAttribute.gpuType must be consistent across matching attributes."),null;r+=h.count*e}const o=new t(r),a=new wn(o,e,n);let l=0;for(let c=0;c<i.length;++c){const h=i[c];if(h.isInterleavedBufferAttribute){const f=l/e;for(let u=0,d=h.count;u<d;u++)for(let g=0;g<e;g++){const x=h.getComponent(u,g);a.setComponent(u+f,g,x)}}else o.set(h.array,l);l+=h.count*e}return s!==void 0&&(a.gpuType=s),a}const ge=3.2,Rc=new O(0,1,0);function rn(i,t,e){let n=!1;for(let s=0,r=e.length-2;s<e.length;r=s,s+=2){const o=e[s],a=e[s+1],l=e[r],c=e[r+1];a>t!=c>t&&i<(l-o)*(t-a)/(c-a)+o&&(n=!n)}return n}function Da(i){const t=new qs;t.moveTo(i[0],-i[1]);for(let e=2;e<i.length;e+=2)t.lineTo(i[e],-i[e+1]);return t.closePath(),t}function I3(i=98713){return()=>(i=Math.imul(i,1664525)+1013904223|0,(i>>>0)/4294967296)}function Ri(i,t,e){const n=[],s=[];for(let o=0;o<i.length;o+=2){const a=Math.max(0,o-2),l=Math.min(i.length-2,o+2),c=i[l]-i[a],h=i[l+1]-i[a+1],f=Math.hypot(c,h)||1;if(n.push(i[o]-h/f*t/2,e,i[o+1]+c/f*t/2,i[o]+h/f*t/2,e,i[o+1]-c/f*t/2),o){const u=o;s.push(u-2,u,u-1,u-1,u,u+1)}}const r=new _e;return r.setAttribute("position",new $t(n,3)),r.setIndex(s),r.computeVertexNormals(),r}function uo(i,t){return i.onBeforeCompile=e=>{e.vertexShader=`varying vec3 surfacePoint;
`+e.vertexShader,e.vertexShader=e.vertexShader.replace("#include <project_vertex>",`surfacePoint=(modelMatrix*vec4(transformed,1.)).xyz;
#include <project_vertex>`),e.fragmentShader=`varying vec3 surfacePoint;
 float shash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float snoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(shash(i),shash(i+vec2(1,0)),f.x),mix(shash(i+vec2(0,1)),shash(i+vec2(1,1)),f.x),f.y);}
 `+e.fragmentShader;const n=t==="road"?"float grain=snoise(surfacePoint.xz*13.);float wear=snoise(surfacePoint.xz*.15);diffuseColor.rgb*=.85+grain*.25+wear*.12;":t==="paver"?"vec2 p=surfacePoint.xz*1.7;float line=min(fract(p.x),fract(p.y));float joint=1.-smoothstep(.025,.055,line);diffuseColor.rgb*=mix(.94+shash(floor(p))*.12,.57,joint);":"vec2 p=surfacePoint.xz;float forest=snoise(p*.009)*.6+snoise(p*.035)*.25+snoise(p*.13)*.15;float outskirts=smoothstep(1900.,3500.,max(abs(p.x)*.8,p.y)+snoise(p*.002)*650.);vec3 fields=mix(vec3(.045,.105,.072),vec3(.105,.17,.105),smoothstep(.37,.72,forest));diffuseColor.rgb=mix(diffuseColor.rgb,fields,outskirts*.95);diffuseColor.rgb*=.88+forest*.22;";t==="horizon"&&(e.fragmentShader=e.fragmentShader.replace("#include <fog_fragment>",`#ifdef USE_FOG
float ridgeBlend=smoothstep(20.,180.,surfacePoint.y);float ridgeFog=1.-exp(-fogDensity*fogDensity*vFogDepth*vFogDepth*mix(1.,.008,ridgeBlend));float field=snoise(surfacePoint.xz*.007);vec3 ridgeHaze=fogColor+vec3(-.055,-.025,.016)*(field*.5+.5);gl_FragColor.rgb=mix(gl_FragColor.rgb,ridgeHaze,ridgeFog);
#endif`)),e.fragmentShader=e.fragmentShader.replace("#include <color_fragment>",`#include <color_fragment>
`+n)},i.customProgramCacheKey=()=>t,i}function U3(i,t){const e=I3(),n=new We;n.name="Jeju harbour, landscape and streets",i.add(n);const s=t.land||[],r=t.water||[],o=t.parks||[],a=t.roads||[],l={trees:0,boats:0,roadSegments:0},c=[],h=()=>ge,f=kh(i,h);f.add("downtown",t);const u=uo(new Gt({color:11184540,roughness:1}),"land"),d=new Gt({color:7829872,roughness:.95}),g=uo(new Gt({color:11184542,roughness:.95}),"paver"),x=uo(new Gt({color:4541003,roughness:.96,side:Fe}),"road"),p=new Gt({color:15000009,roughness:1,side:Fe}),m=new Gt({color:14005591,roughness:1,side:Fe}),_=new Gt({color:6125893,roughness:1});function M(G,et,nt=!1){const Mt=new xe(G,et);return Mt.receiveShadow=!0,Mt.castShadow=nt,n.add(Mt),Mt}function y(G,et,nt=!1){if(!G.length)return;const Mt=G.map(wt=>{const At=wt.index?wt.toNonIndexed():wt.clone();return At.deleteAttribute("uv"),At.deleteAttribute("uv1"),At});M(mi(Mt,!1),et,nt),Mt.forEach(wt=>wt.dispose()),G.forEach(wt=>wt.dispose())}const T=[];for(const G of s){if(G.length<6)continue;const et=new Ir(Da(G),{depth:3.2,bevelEnabled:!1,steps:1});et.rotateX(-Math.PI/2),et.translate(0,0,0),T.push(et)}y(T,u);const A=[];for(const G of o){if(G.length<6)continue;const et=new Hs(Da(G));et.rotateX(-Math.PI/2),et.translate(0,ge+.055,0),A.push(et)}y(A,_);const C=[],v=[],b=[],F=[],P=[];for(const[G,et,nt]of a){if(G.length<4)continue;const Mt=Math.max(2,et||5),wt=nt==="footway"||nt==="path"||nt==="pedestrian";C.push(Ri(G,Mt+(wt?0:3),ge+.08)),wt||v.push(Ri(G,Mt,ge+.12));for(let At=2;At<G.length;At+=2){const Rt=G[At-2],Nt=G[At-1],jt=G[At],te=G[At+1],re=Math.hypot(jt-Rt,te-Nt);if(P.push([Rt,Nt,jt,te,Mt]),l.roadSegments++,Mt<7||wt||re<16)continue;const ee=(jt-Rt)/re,E=(te-Nt)/re;Mt>=13&&F.push(Ri([Rt,Nt,jt,te],.18,ge+.14));const X=Mt>=13?[-Mt*.25,Mt*.25]:[0];for(const it of X)for(let rt=5;rt<re-4;rt+=13){const st=Math.min(rt+4.5,re-3);b.push(Ri([Rt+ee*rt-E*it,Nt+E*rt+ee*it,Rt+ee*st-E*it,Nt+E*st+ee*it],.18,ge+.145))}if(Mt>=12&&re>85&&e()<.32)for(let it=-Mt/2+.8;it<Mt/2-.8;it+=1.3){const rt=Rt+ee*8-E*it,st=Nt+E*8+ee*it;b.push(Ri([rt-ee*1.7,st-E*1.7,rt+ee*1.7,st+E*1.7],.65,ge+.15))}}}y(C,g),y(v,x),y(b,p),y(F,m);const D={time:{value:0},day:{value:1},sunDir:{value:new O(-.45,.8,.3)},shoreMap:{value:null},waterFog:{value:new oe(11717074)}},k=new fn({uniforms:D,vertexShader:`
 varying vec3 world;
 #include <common>
 #include <logdepthbuf_pars_vertex>
 void main(){vec4 p=modelMatrix*vec4(position,1.);world=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;
 #include <logdepthbuf_vertex>
 }`,fragmentShader:`
 uniform float time;uniform float day;uniform vec3 sunDir;uniform sampler2D shoreMap;uniform vec3 waterFog;varying vec3 world;
 #include <common>
 #include <logdepthbuf_pars_fragment>
 float hashW(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float nw(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hashW(i),hashW(i+vec2(1,0)),f.x),mix(hashW(i+vec2(0,1)),hashW(i+vec2(1,1)),f.x),f.y);}
 float rip(vec2 p,float footprint){vec2 drift=vec2(time*.15,time*.1);float a=1.-smoothstep(.8,3.,footprint*.045);float b=1.-smoothstep(.6,2.,footprint*.12);return nw(p*.045+drift*.2)*a*.8+nw(p*.12-drift*.5)*b*.2;}
 void main(){
 #include <logdepthbuf_fragment>
 vec2 p=world.xz;float footprint=max(length(dFdx(p)),length(dFdy(p)));float dist=length(cameraPosition-world);float e=max(1.5,footprint);float dx=rip(p+vec2(e,0.),footprint)-rip(p-vec2(e,0.),footprint);float dz=rip(p+vec2(0.,e),footprint)-rip(p-vec2(0.,e),footprint);
 vec3 v=normalize(cameraPosition-world);float nf=(1.-smoothstep(150.,2400.,dist))*.13/e;vec3 n=normalize(vec3(-dx*nf,1.,-dz*nf));float fres=.025+.975*pow(1.-max(dot(v,n),0.),5.);
 vec2 uv=(p-vec2(-6000.,-5000.))/vec2(12000.,9000.);float shore=texture2D(shoreMap,clamp(uv,0.,1.)).r;float shallows=(1.-smoothstep(.02,.40,shore))*(1.-smoothstep(1800.,7000.,dist));
 vec3 body=mix(vec3(.006,.035,.105),vec3(.008,.24,.255),shallows);vec3 sky=mix(vec3(.055,.13,.23),vec3(.19,.30,.40),pow(1.-max(dot(v,n),0.),3.));
 float sunset=1.-smoothstep(.22,.60,sunDir.y);vec3 reflected=reflect(-v,n);float glow=pow(max(dot(reflected,normalize(sunDir)),0.),7.);sky=mix(sky,vec3(.42,.20,.16),sunset*.55);sky+=vec3(.8,.35,.12)*glow*sunset*.28;vec3 col=mix(body,sky,fres*.62);col+=vec3(.012,.017,.023)*(nw(p*.008+time*.005)-.5)*(1.-smoothstep(2500.,12000.,dist));vec3 halfv=normalize(normalize(sunDir)+v);float nh=max(dot(n,halfv),0.);float spec=pow(nh,90.);float filterWidth=max(fwidth(spec),.003);spec=smoothstep(.20-filterWidth,.85+filterWidth,spec);col+=vec3(1.,.56,.22)*spec*.35*day;
 col=mix(col,vec3(.018,.055,.13),smoothstep(4500.,20000.,dist)*.68);float localLight=(nw(p*.18+vec2(time*.12,time*.08))-.5)*(1.-smoothstep(2.,8.,footprint))*(1.-smoothstep(120.,900.,dist));col+=vec3(.025,.045,.042)*localLight;col*=.012+.988*day;col=mix(col,waterFog,smoothstep(9000.,32000.,dist)*.86);gl_FragColor=vec4(col,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`}),V=new xe(new Un(65e3,65e3),k);V.rotation.x=-Math.PI/2,V.position.y=-.18,V.name="Animated open sea",n.add(V);const N=k.clone();N.uniforms=D,N.polygonOffset=!0,N.polygonOffsetFactor=-1,N.polygonOffsetUnits=-2;const I=[];for(const G of r){if(G.length<6)continue;const et=new Hs(Da(G));et.rotateX(-Math.PI/2),et.translate(0,ge+.065,0),I.push(et)}y(I,N);const U=[],W=[];for(const G of t.quays||[])G.length>=4&&U.push(Ri(G,2.4,ge+.16));y(U,d);const K=new Map,j=60;function ut(G,et,nt,Mt,wt){for(let At=Math.floor(et/j);At<=Math.floor(Mt/j);At++)for(let Rt=Math.floor(nt/j);Rt<=Math.floor(wt/j);Rt++){const Nt=At+","+Rt;K.has(Nt)||K.set(Nt,[]),K.get(Nt).push(G)}}for(const[G]of t.buildings||[]){let et=1/0,nt=1/0,Mt=-1/0,wt=-1/0;for(let At=0;At<G.length;At+=2)et=Math.min(et,G[At]),Mt=Math.max(Mt,G[At]),nt=Math.min(nt,G[At+1]),wt=Math.max(wt,G[At+1]);ut({ring:G},et-4,nt-4,Mt+4,wt+4)}for(const G of P)ut({seg:G},Math.min(G[0],G[2])-G[4],Math.min(G[1],G[3])-G[4],Math.max(G[0],G[2])+G[4],Math.max(G[1],G[3])+G[4]);function xt(G,et){if(!s.some(nt=>rn(G,et,nt))||r.some(nt=>rn(G,et,nt)))return!1;for(const nt of K.get(Math.floor(G/j)+","+Math.floor(et/j))||[]){if(nt.ring&&rn(G,et,nt.ring))return!1;if(nt.seg){const[Mt,wt,At,Rt,Nt]=nt.seg,jt=At-Mt,te=Rt-wt,re=ve.clamp(((G-Mt)*jt+(et-wt)*te)/(jt*jt+te*te||1),0,1);if(Math.hypot(G-Mt-re*jt,et-wt-re*te)<Nt/2+2.6)return!1}}return!0}const Ct=[],Lt=[],Yt=[],ot=[],pt=new Set;function vt(G,et,nt=1){if(!xt(G,et))return;const Mt=Math.floor(G/8)+","+Math.floor(et/8);if(pt.has(Mt))return;pt.add(Mt);const wt=(6+e()*5)*nt,At=e();if(Ct.push([G,ge+wt*.42,et,.25*nt,wt*.84,.25*nt,e()*6.28]),At<.18)ot.push([G,ge+wt,et,wt*.75,wt*.75,wt*.75,e()*6.28]);else if(At<.5)for(let Rt=0;Rt<3;Rt++)Yt.push([G+(e()-.5)*wt*.35,ge+wt*(.72+Rt*.14),et+(e()-.5)*wt*.35,wt*.43,wt*.22,wt*.43,e()*6.28]);else for(let Rt=0;Rt<5;Rt++){const Nt=Rt*2.4;Lt.push([G+Math.cos(Nt)*wt*.18,ge+wt*(.69+e()*.28),et+Math.sin(Nt)*wt*.18,wt*.28,wt*.31,wt*.28,e()*6.28])}l.trees++}for(const G of o){let et=1/0,nt=-1/0,Mt=1/0,wt=-1/0;for(let Rt=0;Rt<G.length;Rt+=2)et=Math.min(et,G[Rt]),nt=Math.max(nt,G[Rt]),Mt=Math.min(Mt,G[Rt+1]),wt=Math.max(wt,G[Rt+1]);const At=Math.min(1200,(nt-et)*(wt-Mt)/85);for(let Rt=0;Rt<At;Rt++){const Nt=et+e()*(nt-et),jt=Mt+e()*(wt-Mt);rn(Nt,jt,G)&&e()<.8&&vt(Nt,jt,1.1)}}for(const[G,et,nt,Mt,wt]of P){if(wt<6)continue;const At=Math.hypot(nt-G,Mt-et),Rt=(nt-G)/(At||1),Nt=(Mt-et)/(At||1);for(let jt=8;jt<At;jt+=22+e()*12)if(e()<.65){const te=e()<.5?-1:1;vt(G+Rt*jt-Nt*(wt/2+4.2)*te,et+Nt*jt+Rt*(wt/2+4.2)*te,.75)}}for(let G=0;G<2200;G++)e()<.25&&vt(-2300+e()*4700,-300+e()*2400,.8);for(let G=400;G<580;G+=18)vt(-69,G,.75),vt(-32,G,.75);function Ut(G,et,nt,Mt=!0){if(!nt.length)return;const wt=et.color.clone();et.color.set(16777215);const At=new Map,Rt=nt.length>500?320:1200;for(const jt of nt){const te=Math.floor(jt[0]/Rt)+","+Math.floor(jt[2]/Rt);At.has(te)||At.set(te,[]),At.get(te).push(jt)}function Nt(jt,te){const re=new On(jt,et,te.length),ee=new Ne;return te.forEach((E,X)=>{ee.position.set(E[0],E[1],E[2]),ee.scale.set(E[3],E[4],E[5]),ee.rotation.set(0,E[6]||0,0),ee.updateMatrix(),re.setMatrixAt(X,ee.matrix),re.setColorAt(X,wt.clone().multiplyScalar(.83+e()*.3))}),re.castShadow=Mt,re.receiveShadow=!0,re.computeBoundingSphere(),n.add(re),re}for(const jt of At.values()){const te=Nt(G,jt);if(nt.length>500){const re=G.type==="IcosahedronGeometry"?3:1,ee=Nt(G.type==="IcosahedronGeometry"?new Fi(1,0):G,jt.filter((E,X)=>X%re===0));ee.castShadow=!1,ee.visible=!1,c.push({near:te,far:ee,center:te.boundingSphere.center.clone()})}}}Ut(new en(.7,1,1,5),new Gt({color:6707527,roughness:1}),Ct),Ut(new Fi(1,1),new Gt({color:4089916,roughness:1}),Lt),Ut(new Fi(1,1),new Gt({color:2706492,roughness:1}),Yt);const q=new _e,H=[];for(let G=0;G<9;G++){const et=G/9*Math.PI*2,nt=Math.cos(et),Mt=Math.sin(et);H.push(0,.05,0,nt*.6,.08,Mt*.6,nt*.9,-.2,Mt*.9,0,.05,0,nt*.9,-.2,Mt*.9,nt*.55-Mt*.12,.01,Mt*.55+nt*.12)}q.setAttribute("position",new $t(H,3)),q.computeVertexNormals(),Ut(q,new Gt({color:4154679,side:Fe,roughness:1}),ot);const mt=[],dt=[],J=[];for(let G=0;G<Ze.n;G++)for(let et=0;et<Ze.n;et++){const nt=Ze.x+et*Ze.width/(Ze.n-1),Mt=Ze.z+G*Ze.depth/(Ze.n-1),wt=Ze.heights[G*Ze.n+et],At=ve.smoothstep(Mt,2600,5600);mt.push(nt,Math.max(0,ge+(wt-ge)*At),Mt);const Rt=ve.clamp(wt/1900,0,1),Nt=new oe().setRGB(.055+Rt*.04,.12+Rt*.025,.09+Rt*.045);dt.push(Nt.r,Nt.g,Nt.b)}for(let G=0;G<Ze.n-1;G++)for(let et=0;et<Ze.n-1;et++){const nt=G*Ze.n+et,Mt=nt+1,wt=nt+Ze.n,At=wt+1,Rt=Ze.z+G*Ze.depth/(Ze.n-1)>2500;Rt&&[nt,Mt,wt].every(Nt=>Ze.heights[Nt]>5)&&J.push(nt,wt,Mt),Rt&&[Mt,wt,At].every(Nt=>Ze.heights[Nt]>5)&&J.push(Mt,wt,At)}const at=new _e;at.setAttribute("position",new $t(mt,3)),at.setAttribute("color",new $t(dt,3)),at.setIndex(J),at.computeVertexNormals(),M(at,uo(new Gt({vertexColors:!0,roughness:1}),"horizon"));const Q=[],lt=[],R=[],yt=[];function L(G,et,nt,Mt,wt,At,Rt,Nt=0){const jt=new nn(wt,At,Rt);jt.rotateY(Nt),jt.translate(et,nt,Mt),G.push(jt)}const $=t.quays||[];for(const G of $)for(let et=2;et<G.length;et+=2){const nt=G[et-2],Mt=G[et-1],wt=G[et],At=G[et+1],Rt=Math.hypot(wt-nt,At-Mt);if(Rt<30||nt<700||Mt>150)continue;const Nt=(wt-nt)/Rt,jt=(At-Mt)/Rt;for(let te=12;te<Rt-8&&!(l.boats>75);te+=22+e()*18){let re=nt+Nt*te-jt*12,ee=Mt+jt*te+Nt*12;if(s.some(Zt=>rn(re,ee,Zt))&&(re=nt+Nt*te+jt*12,ee=Mt+jt*te-Nt*12),s.some(Zt=>rn(re,ee,Zt))||re<1100||re>1800||ee<-1100||ee>-250)continue;const E=7+e()*7,X=E*.29,it=Math.atan2(-jt,Nt)+Math.PI/2,rt=new en(1,.82,1,5,1);rt.scale(X/2,1.1,E/2),rt.rotateY(it),rt.translate(re,.45,ee),Q.push(rt),L(lt,re,1.08,ee,X*.88,.18,E*.8,it),L(lt,re,1.8,ee,X*.62,1.25,E*.24,it),L(yt,re,2.02,ee,X*.66,.4,E*.26,it),L(R,re,4.5,ee,.13,6,.13);const st=new en(.055,.055,E*.65,4);st.rotateZ(Math.PI/2),st.rotateY(it),st.translate(re,5.2,ee),R.push(st),l.boats++;const Vt=nt+Nt*te,qt=Mt+jt*te,Ht=new C0(new O(re,1.2,ee),new O(Vt,3.4,qt));R.push(new Uo(Ht,1,.045,3,!1))}}y(Q,new Gt({color:3169907,roughness:.55}),!0),y(lt,new Gt({color:15065293,roughness:.8}),!0),y(R,new Gt({color:11577749,metalness:.35,roughness:.5})),y(yt,new Gt({color:2638411,roughness:.5}));const B=new We;B.position.set(1548,-.55,-750),B.name="Jeju coastal passenger ferry",n.add(B);const w=new Gt({color:15329501,roughness:.58}),S=new Gt({color:1522532,roughness:.5}),z=new Gt({color:1388603,roughness:.28,metalness:.25}),Z=new Gt({color:15171112,roughness:.6});function tt(G,et,nt,Mt,wt,At,Rt){const Nt=new xe(new nn(Mt,wt,At),Rt);return Nt.position.set(G,et,nt),Nt.castShadow=Nt.receiveShadow=!0,B.add(Nt),Nt}const ct=R3(),gt=new xe(ct,S);gt.castShadow=gt.receiveShadow=!0,B.add(gt),tt(0,5.6,0,16.2,.5,72,w),tt(0,8,-1,14,4.4,58,w),tt(0,11.4,-5,12.5,2.5,43,w),tt(0,13.7,-19,12.8,2.1,12,w),tt(0,14.1,-25.1,11.8,.85,.14,z);for(let G=-5.5;G<=5.5;G+=1.35)tt(G,14.1,-25.22,.08,.94,.1,w);tt(0,14.65,-25.15,12.8,.18,.75,w);for(const G of[-1,1]){tt(G*6.45,14.1,-19,.12,.85,11.4,z);for(let et=-24;et<=-14;et+=2)tt(G*6.55,14.1,et,.08,.94,.08,w);for(let et=-23;et<16;et+=4.5)tt(G*6.2,13.4,et,.09,.9,.09,w);tt(G*6.2,13.85,-4,.09,.09,39,w)}for(const G of[-1,1]){for(let nt=-24;nt<26;nt+=3.3)tt(G*7.03,8.3,nt,.14,1.3,2.1,z);for(let nt=-23;nt<14;nt+=3.2)tt(G*6.3,11.6,nt,.12,.9,1.9,z);tt(G*7.5,5.8,1,.22,.25,72,w);const et=new xe(new Go(.75,4.6,3,8),Z);et.rotation.x=Math.PI/2,et.position.set(G*5.5,13,-3),B.add(et),tt(G*5.5,13.4,-3,1.1,.45,2.4,w);for(let nt=-35;nt<34;nt+=5)tt(G*7.5,6.3,nt,.12,1,.12,w);tt(G*7.5,6.8,0,.12,.12,71,w)}tt(0,16,8,3.5,6,4,S),tt(0,19.1,8,3.6,.5,4.1,Z),tt(0,18,-18,.2,6,.2,w),tt(0,19.6,-18,7,.16,.15,w);for(const[G,et,nt]of[[1402.3,-1653.7,!0],[1855.1,-1143.6,!1]]){const Mt=new We;Mt.position.set(G,ge,et),n.add(Mt);const wt=new xe(new en(2.8,3.4,1,12),d);wt.position.y=.5,Mt.add(wt);for(let Rt=0;Rt<4;Rt++){const Nt=new xe(new en(1.25-Rt*.08,1.35-Rt*.08,2.2,12),new Gt({color:Rt%2===0&&nt?12466484:15065556,roughness:.65}));Nt.position.y=1.5+Rt*2.2,Nt.castShadow=!0,Mt.add(Nt)}const At=new xe(new en(.9,1.2,.7,10),new Gt({color:nt?15092794:15986656,emissive:nt?15413280:16771504,emissiveIntensity:.7}));At.position.y=10,Mt.add(At)}for(const G of[-1,1])tt(G*8.23,3.5,0,.08,.45,62,w);const _t=new Gt({color:14801859,roughness:.45,emissive:15318906,emissiveIntensity:0});for(const G of[-1,1])for(let et=-24;et<=22;et+=7)tt(G*7.12,9.7,et,.18,.12,.45,_t);for(const G of[-1,1])for(let et=28;et<=35;et+=4){const nt=new xe(new en(.18,.22,.55,8),S);nt.position.set(G*4.8,6,et),B.add(nt)}const Dt=new Map;B.updateMatrixWorld(!0);for(const G of[...B.children]){G.updateMatrix();const et=G.geometry.index?G.geometry.toNonIndexed():G.geometry.clone();et.applyMatrix4(G.matrix),et.deleteAttribute("uv");const nt=Dt.get(G.material)||[];nt.push(et),Dt.set(G.material,nt)}B.clear();for(const[G,et]of Dt){const nt=new xe(mi(et),G);nt.castShadow=nt.receiveShadow=!0,B.add(nt)}const Bt=[];for(const G of B.children){const et={time:{value:0},day:{value:1},tint:{value:G.material.color.clone()}};Bt.push(et);const nt=new xe(G.geometry,new fn({uniforms:et,transparent:!0,depthWrite:!1,depthTest:!1,side:Fe,vertexShader:`
 uniform float time;varying vec3 reflectedWorld;
 #include <common>
 #include <logdepthbuf_pars_vertex>
 void main(){vec4 p=modelMatrix*vec4(position,1.);float depth=max(0.,-p.y);p.x+=sin(p.z*.65+depth*.8+time*1.2)*min(1.,depth*.09);p.z+=sin(p.x*.8-depth*.6+time*.8)*depth*.025;reflectedWorld=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;
 #include <logdepthbuf_vertex>
 }`,fragmentShader:`uniform float time,day;uniform vec3 tint;varying vec3 reflectedWorld;
 void main(){float depth=max(0.,-reflectedWorld.y);float fade=exp(-depth*.14);float ripple=.7+.3*sin(reflectedWorld.z*1.7+time*1.8+reflectedWorld.y*2.);gl_FragColor=vec4(mix(vec3(.015,.07,.10),tint*.55,.55)*(.03+.97*day),fade*ripple*.28);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`}));nt.position.set(1548,-.35,-750),nt.scale.y=-1,nt.renderOrder=3,n.add(nt)}const St={time:{value:0},day:{value:1}},ht=new xe(new Un(46,118),new fn({uniforms:St,transparent:!0,depthWrite:!1,vertexShader:"varying vec2 p;void main(){p=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",fragmentShader:`uniform float time,day;varying vec2 p;void main(){vec2 q=abs(p)-vec2(8.5,43.);float d=length(max(q,0.))+min(max(q.x,q.y),0.);float n=sin(p.y*1.8+sin(p.x*2.)+time)*sin(p.x*2.4-time*.7);float foam=(1.-smoothstep(.2,1.25+n*.3,abs(d-.5)))*.42;float wake=(.5+.5*sin(d*4.-time*1.8+n))*(1.-smoothstep(1.,8.,d))*.12;float shade=(1.-smoothstep(0.,5.,d))*.25;float alpha=max(foam+wake,shade);vec3 c=mix(vec3(.01,.04,.055),vec3(.48,.70,.67),clamp((foam+wake)*2.5,0.,1.));gl_FragColor=vec4(c*(.025+.975*day),alpha);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`}));ht.rotation.x=-Math.PI/2,ht.position.set(1548,.035,-750),ht.renderOrder=4,n.add(ht);const It=[];for(const G of[-784,-720])for(const et of[-7,7]){const nt=new C0(new O(1556,4,G),new O(1593,ge+.3,G+et));It.push(new Uo(nt,1,.07,4,!1))}if(y(It,new Gt({color:11445130,roughness:1})),typeof document<"u"){const G=document.createElement("canvas");G.width=512,G.height=96;const et=G.getContext("2d");et.font="bold 54px sans-serif",et.fillStyle="#eeeedd",et.textAlign="center",et.fillText("JEJU FERRY",256,65);const nt=new xe(new Un(19,3.55),new Gt({map:new Mo(G),transparent:!0,depthWrite:!1,roughness:1}));nt.position.set(1539.7,2,-750),nt.rotation.y=-Math.PI/2,n.add(nt)}const kt=[],Ft=[];for(const[G,et,nt,Mt,wt]of P){const At=(G+nt)/2,Rt=(et+Mt)/2;if(Rt<0||Rt>700||At<200||At>500||wt<4||!r.some(ee=>rn(At,Rt,ee)))continue;const Nt=Math.hypot(nt-G,Mt-et),jt=(nt-G)/(Nt||1),te=(Mt-et)/(Nt||1),re=Math.atan2(jt,te);L(kt,At,ge-.4,Rt,wt+.5,.95,Nt,re);for(const ee of[-1,1]){const E=At-te*(wt/2+.1)*ee,X=Rt+jt*(wt/2+.1)*ee;L(Ft,E,ge+1.1,X,.12,.12,Nt,re),L(Ft,E,ge+.6,X,.08,.08,Nt,re);for(let it=-Nt/2;it<Nt/2;it+=3)L(Ft,E+jt*it,ge+.6,X+te*it,.12,1.2,.12)}}y(kt,g,!0),y(Ft,new Gt({color:6384485,metalness:.4,roughness:.6}),!0);const Xt=[],Y=[],Pt=[],Et=[],Ot=[],bt=[],ft=[];let zt=0;for(const G of $){if(zt>=5)break;for(let et=2;et<G.length&&zt<5;et+=2){const nt=G[et-2],Mt=G[et-1],wt=G[et],At=G[et+1],Rt=Math.hypot(wt-nt,At-Mt);if(Rt<110||nt<650||Mt>300)continue;const Nt=(wt-nt)/Rt,jt=(At-Mt)/Rt,te=(nt+wt)/2,re=(Mt+At)/2;let ee=1;s.some(Kt=>rn(te-jt*13,re+Nt*13,Kt))||(ee=-1);const E=te-jt*13*ee,X=re+Nt*13*ee;if(!s.some(Kt=>rn(E,X,Kt)))continue;const it=Math.atan2(Nt,jt),rt=E3(E,X,ge,Nt,jt,ee);Xt.push(...rt.painted),Pt.push(...rt.steel),Et.push(...rt.glass),bt.push(Ac(E,X,ge+.18,5.5,5.5)),L(Xt,E,ge+20.2,X,5,.5,4,it),L(Xt,E,ge+22.3,X,5.2,.3,4.2,it);const st=new en(.48,.7,37,4),Vt=new O(E,ge+22,X),qt=new O(E+jt*31*ee,ge+37,X-Nt*31*ee),Ht=new zn().setFromUnitVectors(Rc,qt.clone().sub(Vt).normalize());st.applyQuaternion(Ht);const Zt=Vt.clone().add(qt).multiplyScalar(.5);st.translate(Zt.x,Zt.y,Zt.z),Xt.push(st),L(Xt,qt.x,ge+23,qt.z,.09,28,.09);for(let Kt=0;Kt<6;Kt++){const he=E-jt*20*ee+Nt*(Kt%3-1)*7,fe=X+Nt*20*ee+jt*(Kt%3-1)*7;s.some(ie=>rn(he,fe,ie))&&L(Y,he,ge+1.4+Math.floor(Kt/3)*2.7,fe,5.9,2.6,2.4,it)}zt++}}for(let G=0;G<7;G++)for(let et=0;et<7;et++){const nt=1610+et*10,Mt=-685-G*22;if(!xt(nt,Mt))continue;const wt=1+Math.floor(e()*3);for(let At=0;At<wt;At++)L(Y,nt,ge+1.35+At*2.65,Mt,2.44,2.6,12.2)}const se=[],ue=[],ce=[];for(let G=-900;G<-640;G+=17)if(s.some(et=>rn(1596,G,et))){L(ue,1596,ge+.45,G,.65,.9,.65),L(ue,1596,ge+.8,G,1.2,.2,.45);const et=new en(.48,.55,1.8,10);et.translate(1593,ge-1.1,G),ce.push(et)}for(let G=-850;G<-670;G+=35)xt(1665,G)&&(L(se,1665,ge+1.7,G,7,3.4,14),L(se,1665,ge+3.6,G,7.4,.3,14.5));y(se,new Gt({color:12698812,roughness:.9}),!0),y(ue,new Gt({color:4474949,roughness:.9}),!0),y(Xt,new Gt({color:12087101,roughness:.75}),!0);const ae=[];Y.forEach((G,et)=>{T3(G),G.computeBoundingBox();const nt=G.boundingBox;L(ae,(nt.min.x+nt.max.x)/2,nt.min.y+1.65,nt.min.z-.018,Math.min(2.8,(nt.max.x-nt.min.x)*.55),.22,.035),L(ae,(nt.min.x+nt.max.x)/2,nt.min.y+1.22,nt.min.z-.018,Math.min(1.9,(nt.max.x-nt.min.x)*.4),.12,.035);const Mt=(nt.min.x+nt.max.x)/2,wt=(nt.min.z+nt.max.z)/2,At=G.parameters.width,Rt=G.parameters.depth,Nt=Math.atan2(-G.attributes.normal.getZ(0),G.attributes.normal.getX(0)),jt=(E,X,it,rt,st,Vt)=>L(Ot,Mt+Math.cos(Nt)*E+Math.sin(Nt)*it,X,wt-Math.sin(Nt)*E+Math.cos(Nt)*it,rt,st,Vt,Nt);nt.min.y<ge+.3&&bt.push(Ac(Mt,wt,ge+.18,nt.max.x-nt.min.x+1.1,nt.max.z-nt.min.z+1.1));for(const E of[-1,1]){for(const X of[-1,1])jt(E*(At/2-.04),nt.min.y+1.3,X*(Rt/2-.04),.09,2.6,.09);for(const X of[nt.min.y+.055,nt.max.y-.055])jt(E*(At/2-.035),X,0,.08,.11,Rt);jt(E*At*.22,nt.min.y+1.3,-Rt/2-.03,.045,2.25,.065)}const te=new oe([10111287,4088437,6914410,12098402][et%4]),re=G.attributes.position,ee=[];for(let E=0;E<re.count;E++)ee.push(te.r,te.g,te.b);G.setAttribute("color",new $t(ee,3))}),y(Y,A3(),!0),y(ae,new Gt({color:14211529,roughness:.9})),y(Pt,new Gt({color:4803912,roughness:.7,metalness:.2}),!0),y(Et,new Gt({color:2835790,roughness:.28,metalness:.2})),y(Ot,new Gt({color:8356983,roughness:.8,metalness:.15}),!0),y(bt,C3()),y(ce,new Gt({color:2436654,roughness:.95}),!0);for(let G=-900;G<-640;G+=12)s.some(et=>rn(1594,G,et))&&L(ft,1594,ge+.185,G,.16,.015,5.6);y(ft,new Gt({color:12168304,roughness:1}));const qe=[],Se=new Map;for(const G of s)for(let et=0;et<G.length;et+=2){const nt=(et+2)%G.length,Mt=G[et].toFixed(1)+","+G[et+1].toFixed(1),wt=G[nt].toFixed(1)+","+G[nt+1].toFixed(1),At=Mt<wt?Mt+"|"+wt:wt+"|"+Mt,Rt=Se.get(At);Rt?Rt.count++:Se.set(At,{count:1,line:[G[et],G[et+1],G[nt],G[nt+1]]})}const Ve=[...Se.values()].filter(G=>G.count===1).map(G=>G.line),Ye=256,ri=new Uint8Array(Ye*Ye);ri.fill(255);for(const[G,et,nt,Mt]of Ve){const wt=Math.hypot(nt-G,Mt-et),At=Math.max(1,Math.ceil(wt/30));for(let Rt=0;Rt<=At;Rt++){const Nt=G+(nt-G)*Rt/At,jt=et+(Mt-et)*Rt/At,te=Math.round((Nt+6e3)/12e3*Ye),re=Math.round((jt+5e3)/9e3*Ye);for(let ee=-14;ee<=14;ee++)for(let E=-14;E<=14;E++){const X=te+E,it=re+ee;if(X<0||it<0||X>=Ye||it>=Ye)continue;const rt=Math.min(255,Math.round(Math.hypot(E*12e3/Ye,ee*9e3/Ye)/650*255)),st=it*Ye+X;ri[st]=Math.min(ri[st],rt)}}}const oi=new ks(ri,Ye,Ye,ko);oi.minFilter=oi.magFilter=Ke,oi.needsUpdate=!0,D.shoreMap.value=oi;function En(G,et,nt,Mt){const wt=Math.hypot(nt-G,Mt-et)||1,At=-(Mt-et)/wt,Rt=(nt-G)/wt,Nt=(G+nt)/2,jt=(et+Mt)/2;return r.some(te=>rn(Nt+At,jt+Rt,te)||rn(Nt-At,jt-Rt,te))}for(const G of Ve)for(let et=0;et<2;et+=2){const nt=(et+2)%G.length,Mt=G[et],wt=G[et+1],At=G[nt],Rt=G[nt+1],Nt=Math.hypot(At-Mt,Rt-wt);if(wt>900||Rt>900||Nt>900||Nt<2||En(Mt,wt,At,Rt))continue;const jt=(At-Mt)/Nt,te=(Rt-wt)/Nt;let re=1;const ee=(Mt+At)/2,E=(wt+Rt)/2;s.some(it=>rn(ee-te*5,E+jt*5,it))&&(re=-1);const X=Ri([Mt,wt,At,Rt],2.6,ge+.02);qe.push(X),Nt<350&&W.push(Ri([Mt-te*3*re,wt+jt*3*re,At-te*3*re,Rt+jt*3*re],1.5,.02))}const os=[];for(const G of Ve){const[et,nt,Mt,wt]=G,At=Math.hypot(Mt-et,wt-nt);if(At<6||At>500||nt>200||nt<-2100||Math.abs(et)>3500||En(et,nt,Mt,wt))continue;const Rt=(Mt-et)/At,Nt=(wt-nt)/At;let jt=1;s.some(te=>rn((et+Mt)/2-Nt*5,(nt+wt)/2+Rt*5,te))&&(jt=-1);for(let te=2;te<At;te+=4.5){const re=et+Rt*te-Nt*3.5*jt,ee=nt+Nt*te+Rt*3.5*jt;s.some(E=>rn(re,ee,E))||os.push([re,.35,ee,1.25,1.25,1.25,e()*6.28])}}const js=[];for(let G=0;G<4;G++){const et=new O(Math.cos(G*2.4),G===0?1:-.35,Math.sin(G*2.4)).normalize(),nt=new en(.27,.46,2.4,5);nt.applyQuaternion(new zn().setFromUnitVectors(Rc,et)),nt.translate(et.x*.55,et.y*.55,et.z*.55),js.push(nt.toNonIndexed())}return Ut(mi(js),new Gt({color:8948869,roughness:1}),os),y(qe,d),y(W,new Bs({color:12705235,transparent:!0,opacity:.36,depthWrite:!1,side:Fe})),{ground:h,stats:l,update(G,et,nt=1,Mt){if(f.update(G,et,Mt,nt),_t.emissiveIntensity=(1-nt)*1.1,Mt)for(const At of c){const Rt=Mt.position.distanceTo(At.center);At.near.visible=Rt<430,At.far.visible=Rt>=430&&Rt<(Mt.position.y<80?1500:5e3)}i.fog&&D.waterFog.value.copy(i.fog.color);for(const At of Bt)At.time.value=et,At.day.value=nt;St.time.value=et,St.day.value=nt,D.time.value=et,D.day.value=nt;const wt=i.children.find(At=>At.isDirectionalLight);wt&&D.sunDir.value.copy(wt.position).sub(wt.target.position).normalize()}}}const De=i=>{const t=Math.sin(i*127.1+311.7)*43758.5453;return t-Math.floor(t)},fo=["#d9d1bc","#c6c1af","#bfb6a5","#e3d9c5","#bca58c","#9c9c92","#c3bcae","#dbd6c9","#ad9f90","#b5b9b0"],ws=["#667b83","#485b63","#b17b5c","#77786d","#4e5555","#86918b","#957e6a","#839d87","#547a9c","#a65d4c","#a8a397"];function N3(i,t,e){const n=new We;n.name="Jeju architecture",i.add(n);const s={value:0},r=new Gt({color:16777215,vertexColors:!0,roughness:.88});r.onBeforeCompile=q=>{q.uniforms.uNight=s,q.vertexShader=q.vertexShader.replace("#include <common>",`#include <common>
attribute vec3 buildingStyle; varying vec3 vStyle; varying vec3 vBuildingPosition; varying vec3 vBuildingNormal;`).replace("#include <begin_vertex>",`#include <begin_vertex>
vBuildingPosition = position; vBuildingNormal = normal; vStyle=buildingStyle;`),q.fragmentShader=q.fragmentShader.replace("#include <common>",`#include <common>
      varying vec3 vStyle; varying vec3 vBuildingPosition; varying vec3 vBuildingNormal; uniform float uNight;
      float architecturalHash(vec2 p) { return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }`).replace("#include <color_fragment>",`#include <color_fragment>
      vec3 p = vBuildingPosition; vec3 n = abs(vBuildingNormal);
      float side = step(n.z,n.x); float horizontal = mix(p.x,p.z,side);
      vec2 grid = vec2((horizontal+vStyle.x*7.0) / (2.6+vStyle.x*1.9), p.y / (2.85+vStyle.y*.4));
      vec2 f = fract(grid); vec2 cell = floor(grid);
      vec2 aa=max(fwidth(grid),vec2(.002));
      float pane = smoothstep(.20-aa.x,.20+aa.x,f.x)*(1.0-smoothstep(.78-aa.x,.78+aa.x,f.x))*smoothstep(.24-aa.y,.24+aa.y,f.y)*(1.0-smoothstep(.80-aa.y,.80+aa.y,f.y));
      float frame = step(.17,f.x)*step(f.x,.81)*step(.21,f.y)*step(f.y,.83);
      float facade = (1.0-step(.3,n.y))*vStyle.z;
      float grime = .91 + .055*sin(p.y*.61+vStyle.x*20.0)*sin(horizontal*.83) + .035*architecturalHash(floor(p.xy*7.0));
      grime *= .88+.12*smoothstep(3.0,6.0,p.y);
      diffuseColor.rgb *= grime;
      diffuseColor.rgb = mix(diffuseColor.rgb,vec3(.33,.36,.35),frame*facade*.65);
      vec3 glass = mix(vec3(.08,.15,.17),vec3(.37,.48,.49),smoothstep(.2,.9,f.y));
      glass += .06*sin(horizontal*.36+p.y*.8);
      float curtain=step(.71,architecturalHash(cell+vStyle.xy));
      glass=mix(glass,vec3(.53,.49,.39),curtain*.5);
      float mullion=1.0-smoothstep(.008,.025,abs(f.x-.49));
      glass=mix(glass,vec3(.45,.46,.41),mullion*.65);
      float lit = step(.66,architecturalHash(cell+vec2(13.0,4.0)))*uNight;
      glass = mix(glass,vec3(1.0,.70,.32),lit*.9);
      diffuseColor.rgb = mix(diffuseColor.rgb,glass,pane*facade);
      totalEmissiveRadiance += vec3(1.0,.49,.16)*pane*facade*lit*.65;`)};const o=new Gt({color:16777215,vertexColors:!0,roughness:.91}),a=new Map,l=new Map,c=new Ee,h=new zn,f=new O,u=new O,d=new O(0,1,0),g={concrete:new Gt({color:"#bbb7a8",roughness:.95}),basalt:new Gt({color:"#414444",roughness:1}),trim:new Gt({color:"#d4cfbe",roughness:.7}),glass:new Gt({color:"#283f48",metalness:.35,roughness:.23}),metal:new Gt({color:"#8e9896",metalness:.45,roughness:.52}),tank:new Gt({color:"#9aabb0",metalness:.55,roughness:.42}),blue:new Gt({color:"#3b677e",roughness:.75}),rust:new Gt({color:"#935e49",roughness:.9}),cream:new Gt({color:"#d6cfb9",roughness:.8}),red:new Gt({color:"#824331",roughness:.8}),green:new Gt({color:"#395c51",roughness:.82}),solar:new Gt({color:"#233a4a",metalness:.58,roughness:.3}),white:new Gt({color:"#deded5",metalness:.2,roughness:.45}),black:new Gt({color:"#242b2d",roughness:.67})};g.shop=new Gt({color:"#354e50",roughness:.28,metalness:.1,emissive:"#ffc47b",emissiveIntensity:0}),g.bulb=new Gt({color:"#fff1ca",emissive:"#ffc06a",emissiveIntensity:1});const x=new en(.5,.5,1,12);x.rotateX(Math.PI/2);const p=new Ws(.5,8,6),m=new nn(1,1,1),_=new en(.5,.5,1,10);function M(q,H,mt,dt,J,at,Q,lt=0,R="box"){if(![H,mt,dt,J,at,Q].every(Number.isFinite)||Math.min(J,at,Q)<=0)return;const yt=q+":"+R+":"+Math.floor(H/400)+":"+Math.floor(dt/400);l.has(yt)||l.set(yt,{material:q,geometry:R,items:[]}),l.get(yt).items.push([H,mt,dt,J,at,Q,lt])}function y(q,H,mt,dt){const J=H+":"+Math.floor(mt/400)+":"+Math.floor(dt/400);a.has(J)||a.set(J,{type:H,items:[]}),a.get(J).items.push(q)}function T(q,H){const mt=q.attributes.position.count,dt=new Float32Array(mt*3),J=new oe(H);for(let yt=0;yt<mt;yt++)J.toArray(dt,yt*3);q.setAttribute("color",new wn(dt,3)),q.computeBoundingBox();const at=new O;q.boundingBox.getCenter(at);const Q=new Float32Array(mt*3),lt=at.x*.37+at.z*.71,R=Math.hypot(at.x-(C?.[0]??0),at.z-(C?.[1]??0))<105;for(let yt=0;yt<mt;yt++)Q.set([De(lt),De(lt+3),R?0:1],yt*3);return q.setAttribute("buildingStyle",new wn(Q,3)),q}const A=t.spots?.market||[0,500];let C=[A[0],A[1]],v=[A[0],A[1]+65],b=1/0;for(const[q,H,mt]of t.roads||[])if(!(H<5||H>19||/foot|path|motorway/.test(mt)))for(let dt=0;dt<q.length-2;dt+=2){const J=q[dt+2]-q[dt],at=q[dt+3]-q[dt+1],Q=Math.hypot(J,at);if(Q<65)continue;const lt=(q[dt]+q[dt+2])/2,R=(q[dt+1]+q[dt+3])/2,yt=Math.hypot(lt-A[0],R-A[1])+Math.abs(H-9)*15;yt<b&&(b=yt,C=[lt,R],v=[lt+J/Q*65,R+at/Q*65])}const F=[],P=[],D=[],k=[],V=[],N={buildings:0,roofDetails:0,facadeDetails:0,vehicles:0,chunks:0};for(let q=0;q<t.buildings.length;q++){const[H,mt,dt]=t.buildings[q];if(H.length<6)continue;let J=0,at=0,Q=1/0,lt=-1/0,R=1/0,yt=-1/0;for(let ht=0;ht<H.length;ht+=2)J+=H[ht],at+=H[ht+1],Q=Math.min(Q,H[ht]),lt=Math.max(lt,H[ht]),R=Math.min(R,H[ht+1]),yt=Math.max(yt,H[ht+1]);J/=H.length/2,at/=H.length/2;const L=lt-Q,$=yt-R,B=q+91;if(L<2||$<2)continue;const w=e(J,at),S=De(B),z=mt>1?mt:/apart|hotel/.test(dt)?18+S*24:/industrial|warehouse/.test(dt)?5+S*5:5.8+Math.floor(S*4)*3.05,Z=new qs;Z.moveTo(H[0],-H[1]);for(let ht=2;ht<H.length;ht+=2)Z.lineTo(H[ht],-H[ht+1]);Z.closePath();const tt=new Ir(Z,{depth:z,bevelEnabled:!1,steps:1,curveSegments:1});tt.rotateX(-Math.PI/2),tt.translate(0,w,0),tt.clearGroups(),y(T(tt,fo[Math.floor(De(B+2)*fo.length)]),"wall",J,at);let ct=0;for(let ht=0;ht<H.length;ht+=2){const It=(ht+2)%H.length;ct+=H[ht]*H[It+1]-H[It]*H[ht+1]}if(z<10&&L<24&&$<24&&Math.abs(ct)*.5/(L*$)>.94&&De(B+20)>.55){const ht=Math.min(L,$)*.23,It=[Q,w+z+.12,R],kt=[lt,w+z+.12,R],Ft=[lt,w+z+.12,yt],Xt=[Q,w+z+.12,yt],Y=[Q,w+z+ht,at],Pt=[lt,w+z+ht,at],Et=[...It,...kt,...Pt,...It,...Pt,...Y,...Xt,...Y,...Pt,...Xt,...Pt,...Ft,...It,...Y,...Xt,...kt,...Ft,...Pt];for(let bt=0;bt<Et.length;bt+=9)for(let ft=0;ft<3;ft++){const zt=Et[bt+3+ft];Et[bt+3+ft]=Et[bt+6+ft],Et[bt+6+ft]=zt}const Ot=new _e;Ot.setAttribute("position",new $t(Et,3)),Ot.computeVertexNormals(),y(T(Ot,ws[Math.floor(De(B+8)*ws.length)]),"pitched",J,at)}const gt=new Hs(Z);gt.rotateX(-Math.PI/2),gt.translate(0,w+z+.025,0),y(T(gt,ws[Math.floor(De(B+8)*ws.length)]),"roof",J,at),N.buildings++;const _t=Math.hypot(J-C[0],at-C[1]),Dt=_t<190,Bt=w+z;if(Dt||De(B+3)>.45){for(let ht=0;ht<H.length;ht+=2){const It=(ht+2)%H.length,kt=H[It]-H[ht],Ft=H[It+1]-H[ht+1],Xt=Math.hypot(kt,Ft);Xt<.5||M("concrete",(H[It]+H[ht])/2,Bt+.3,(H[It+1]+H[ht+1])/2,Xt,.6,.16,-Math.atan2(Ft,kt))}if(L>7&&$>7&&(M("cream",J,Bt+1.05,at,Math.min(L*.22,4.2),2.1,Math.min($*.2,3.5)),De(B+5)>.45&&(M("tank",J+Math.min(L*.2,4),Bt+1,at,1.6,1.8,1.6,0,"cylinder"),N.roofDetails++),De(B+6)>.6))for(let ht=0;ht<3;ht++)M("solar",J-2+ht*1.2,Bt+.55,at+2,1.1,.16,2.1,.12);N.roofDetails++}if(!Dt)continue;let St=0;for(let ht=0;ht<H.length;ht+=2){const It=(ht+2)%H.length;St+=H[ht]*H[It+1]-H[It]*H[ht+1]}for(let ht=0;ht<H.length;ht+=2){const It=(ht+2)%H.length,kt=H[It]-H[ht],Ft=H[It+1]-H[ht+1],Xt=Math.hypot(kt,Ft);if(Xt<3.5||Xt>100)continue;const Y=kt/Xt,Pt=Ft/Xt,Et=St>0?Pt:-Pt,Ot=St>0?-Y:Y,bt=-Math.atan2(Ft,kt),ft=Math.max(1,Math.floor(Xt/3.4));for(let zt=0;zt<ft;zt++){const se=(zt+.5)*Xt/ft,ue=H[ht]+Y*se,ce=H[ht+1]+Pt*se,ae=(Se,Ve,Ye,ri,oi,En=.1)=>M(Se,ue+Et*En,Ve,ce+Ot*En,Ye,ri,oi,bt);for(let Se=1;Se<Math.min(_t<105?6:1,Math.floor(z/3.05));Se++){const Ve=w+Se*3.05+1.48;if(ae("trim",Ve,2.02,1.83,.13),ae("glass",Ve+.03,1.77,1.53,.14,.18),ae("trim",Ve+.03,.055,1.55,.14,.27),De(B+zt*3+Se)>.52&&ae("cream",Ve+.24,.5,1.02,.04,.29),ae("metal",Ve+.1,1.7,.045,.04,.3),ae("trim",Ve-.9,2.17,.15,.38,.22),De(B+ht+zt+Se*7)>.75){ae("white",Ve-.6,.8,.55,.4,.43),ae("metal",Ve-.6,.61,.35,.02,.65);for(let Ye=0;Ye<4;Ye++)ae("black",Ve-.73+Ye*.08,.53,.025,.025,.68)}De(B+ht+zt+Se*19)>.9&&(ae("concrete",Ve-.94,2.6,.18,.92,.6),ae("metal",Ve-.43,2.6,.045,.055,1.03))}ae("basalt",w+.28,Xt/ft-.08,.56,.22),ae("trim",w+1.65,Math.min(3,Xt/ft-.2),2.5,.18),ae("shop",w+1.56,Math.min(2.65,Xt/ft-.4),2.1,.18,.17),ae("metal",w+1.56,.06,2.1,.2,.28);const qe=["green","rust","blue","cream"][Math.floor(De(B+ht)*4)];if(ae(qe,w+3.04,Math.min(3.1,Xt/ft-.05),.25,.85,.45),ae(qe,w+2.86,Math.min(3.1,Xt/ft-.05),.25,.08,.85),_t<120){for(let Se=-3;Se<=3;Se++)M("cream",ue+Y*Se*.4+Et*.46,w+3.18,ce+Pt*Se*.4+Ot*.46,.13,.025,.85,bt);ae("metal",w+1.54,.06,2.2,.12,.32),ae("metal",w+2.32,2.5,.055,.05,.32),ae("metal",w+1.46,2.5,.045,.05,.32),ae("trim",w+1.54,.055,2.2,.08,.34),ae("basalt",w+.65,2.5,.055,.05,.32),zt%2===0&&(ae("black",w+2.65,.08,.4,.55,.51),M("bulb",ue+Et*.77,w+2.5,ce+Ot*.77,.18,.22,.18,0,"sphere"),k.push([ue+Et*1.1,w+2.45,ce+Ot*1.1]),P.push([ue+Et*.8,w+.72,ce+Ot*.8+.065]))}if(zt%2===0&&(ae(qe,w+3.7,Math.min(Xt/ft*.94,3.4),1,.24,.22),typeof document<"u"&&U(ue+Et*.52,w+3.7,ce+Ot*.52,Math.min(Xt/ft*.87,3.15),.9,bt+(St>0?Math.PI:0),B+ht+zt)),zt===0&&De(B+ht+32)>.45){D.push([ue+Et*.65,ce+Ot*.65]),ae("rust",w+.34,.55,.65,.55,.65);for(let Se=0;Se<3;Se++)M("green",ue+Et*.65+Y*(Se-1)*.19,w+.9+Se*.13,ce+Ot*.65+Pt*(Se-1)*.19,.57,.65,.57,0,"sphere");ae("basalt",w+.12,1.6,.24,.7,.65),ae("cream",w+.93,.22,.1,.4,.7),De(B+ht+33)>.65&&(ae("rust",w+.55,1.15,.1,.55,.72),ae("metal",w+.3,.08,.5,.5,.72))}if(zt===1&&De(B+ht+36)>(_t<65?.45:.82)){ae("blue",w+.5,1.2,.48,.42,.7),ae("black",w+.78,.65,.12,.4,.7);for(const Se of[-1,1])M("black",ue+Y*Se*.46+Et*.7,w+.25,ce+Pt*Se*.46+Ot*.7,.43,.43,.14,bt,"wheel");ae("metal",w+1.02,.07,.6,.12,1.15)}N.facadeDetails++}De(B+ht)>.5&&M("metal",(H[ht]+H[It])/2+Et*.25,w+z*.45,(H[ht+1]+H[It+1])/2+Ot*.25,.09,z*.9,.09,bt)}}const I=[];P.sort((q,H)=>Math.hypot(q[0]-C[0],q[2]-C[1])-Math.hypot(H[0]-C[0],H[2]-C[1]));for(const q of P)if(!(q[2]>C[1]+3||q[2]<C[1]-85||Math.abs(q[0]-C[0])>15)&&!D.some(H=>Math.hypot(q[0]-H[0],q[2]-H[1])<1.3)&&!I.some(H=>Math.hypot(q[0]-H[0],q[2]-H[2])<16)&&!(Math.hypot(q[0]+57.1,q[2]-478)<2||Math.hypot(q[0]+56.4,q[2]-470)<2)&&(I.push(q),M("black",q[0],q[1]-.04,q[2]-.065,.72,1.3,.1),I.length===4))break;P.length=0,P.push(...I),N.menuBoards=P.length;function U(q,H,mt,dt,J,at,Q){F.push({x:q,y:H,z:mt,w:dt,h:J,angle:at,seed:Q})}if(F.length&&typeof document<"u"){const q=document.createElement("canvas");q.width=1024,q.height=512;const H=q.getContext("2d"),mt=["식당","국수","카페","생선가게","정육점","분식","세탁","상회"],dt=[];for(let R=0;R<8;R++)H.fillStyle=R%2?"#284b49":"#d8c9a8",H.fillRect(R%2*512,Math.floor(R/2)*128,512,128),H.fillStyle=R%2?"#efe4c9":"#3b423a",H.font="800 88px sans-serif",H.textAlign="center",H.textBaseline="middle",H.fillText(mt[R],R%2*512+256,Math.floor(R/2)*128+66);const J=new Mo(q);J.colorSpace=hn;for(const R of F){const yt=Math.floor(De(R.seed)*8),L=new Un(R.w,R.h),$=L.attributes.uv;for(let B=0;B<$.count;B++)$.setXY(B,($.getX(B)+yt%2)/2,($.getY(B)+3-Math.floor(yt/2))/4);L.rotateY(R.angle),L.translate(R.x,R.y,R.z),dt.push(L)}const at=mi(dt),Q=new Gt({map:J,emissiveMap:J,emissive:"#ffffff",emissiveIntensity:.35,roughness:.78,side:Fe});g.sign=Q;const lt=new xe(at,Q);lt.castShadow=!1,n.add(lt),dt.forEach(R=>R.dispose())}if(typeof document<"u"){const q=($,B)=>{const w=document.createElement("canvas");return w.width=$,w.height=B,[w,w.getContext("2d")]},[H,mt]=q(512,768);mt.fillStyle="#193c38",mt.fillRect(0,0,512,768),mt.strokeStyle="#e8c991",mt.lineWidth=12,mt.strokeRect(20,20,472,728),mt.textAlign="center",mt.fillStyle="#f7e2b9",mt.font="bold 72px sans-serif",mt.fillText("오늘의 커피",256,112),mt.fillStyle="#f8ead1",mt.fillRect(155,178,175,105),mt.strokeStyle="#f8ead1",mt.lineWidth=16,mt.beginPath(),mt.arc(335,223,33,-Math.PI/2,Math.PI/2),mt.stroke(),mt.fillStyle="#eea445",mt.beginPath(),mt.arc(256,407,64,0,Math.PI*2),mt.fill(),mt.fillStyle="#84a56b",mt.beginPath(),mt.ellipse(278,341,35,12,-.45,0,Math.PI*2),mt.fill(),mt.fillStyle="#f7e2b9",mt.font="bold 49px sans-serif",mt.fillText("커피  4,000",256,550),mt.fillText("감귤차  5,000",256,626);const dt=new Mo(H);dt.colorSpace=hn,dt.anisotropy=4;const J=new Gt({map:dt,emissiveMap:dt,emissive:"#ffffff",emissiveIntensity:.35,roughness:.85,side:Fe});g.menu=J;const at=[];for(const $ of P){const B=new Un(.65,1.19);B.translate(...$),at.push(B)}at.length&&(n.add(new xe(mi(at),J)),at.forEach($=>$.dispose()));const[Q,lt]=q(2048,768);lt.fillStyle="#e3d5b7",lt.fillRect(0,0,2048,768);for(let $=0;$<4;$++){lt.fillStyle=["#174d62","#216f83","#4697a2","#79b9b3"][$],lt.beginPath(),lt.moveTo(0,768);for(let B=0;B<=2048;B+=8)lt.lineTo(B,540+$*47+Math.sin(B*.011+$*.9)*45);lt.lineTo(2048,768),lt.closePath(),lt.fill()}lt.strokeStyle="#365c42",lt.lineWidth=17,lt.beginPath(),lt.moveTo(1100,470),lt.bezierCurveTo(1350,180,1540,320,1810,100),lt.stroke();for(const[$,B,w]of[[1230,380,96],[1490,282,117],[1740,236,86]]){const S=lt.createRadialGradient($-w*.25,B-w*.3,10,$,B,w);S.addColorStop(0,"#ffd27a"),S.addColorStop(.6,"#ed9a31"),S.addColorStop(1,"#ce6e22"),lt.fillStyle=S,lt.beginPath(),lt.arc($,B,w,0,Math.PI*2),lt.fill(),lt.fillStyle="#4e784b",lt.beginPath(),lt.ellipse($+25,B-w-6,60,22,-.5,0,Math.PI*2),lt.fill(),lt.fillStyle="#e9b054";for(let z=0;z<30;z++){const Z=De(z+$)*6.28,tt=Math.sqrt(De(z+B))*w*.8;lt.beginPath(),lt.arc($+Math.cos(Z)*tt,B+Math.sin(Z)*tt,2,0,6.28),lt.fill()}}lt.fillStyle="#245669",lt.font="bold 142px sans-serif",lt.fillText("바다 곁, 제주",100,250),lt.font="45px sans-serif",lt.fillText("감귤 향이 머무는 골목",110,342);const R=new Mo(Q);R.colorSpace=hn,R.anisotropy=4;const yt=new Gt({map:R,roughness:1,side:Fe}),L=new xe(new Un(15,4.2),yt);L.rotation.y=1.51,L.position.set(-56.87,e(-57,464)+2.55,464.05),L.receiveShadow=!0,n.add(L)}const W=g.glass;W&&(W.roughness=.24,W.metalness=.22,W.onBeforeCompile=q=>{q.vertexShader=`varying vec3 glazingNormal;
`+q.vertexShader,q.vertexShader=q.vertexShader.replace("#include <defaultnormal_vertex>",`#include <defaultnormal_vertex>
glazingNormal=normalize(transformedNormal);`),q.fragmentShader=`varying vec3 glazingNormal;
`+q.fragmentShader,q.fragmentShader=q.fragmentShader.replace("#include <color_fragment>",`#include <color_fragment>
        float skyReflection=pow(1.-abs(normalize(glazingNormal).z),2.);
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.22,.34,.39),.16+skyReflection*.18);
      `)},W.customProgramCacheKey=()=>"street-glazing-depth-v1"),g.fruit=new Gt({color:"#ee9a32",roughness:.76});for(let q=0;q<3;q++){const H=-56.4+q*.04,mt=470.5-q*.9,dt=e(H,mt);M("rust",H,dt+.23,mt,.64,.46,.74);for(let J=0;J<4;J++)M("cream",H+.33,dt+.12+J*.09,mt,.03,.035,.71);for(let J=0;J<3;J++)for(let at=0;at<3;at++)M("fruit",H-.21+J*.21,dt+.5,mt-.24+at*.22,.18,.18,.18,0,"sphere")}const K=-57.1,j=478,ut=e(K,j);M("cream",K,ut+.53,j,.44,.56,1.22),M("black",K,ut+.88,j+.2,.43,.13,.69),M("cream",K,ut+.86,j-.47,.4,.86,.17),M("metal",K,ut+1.29,j-.49,.68,.055,.08),M("white",K,ut+1.12,j-.58,.26,.19,.1);for(const q of[-.56,.56])M("black",K,ut+.24,j+q,.47,.47,.16,Math.PI/2,"wheel"),M("metal",K+.09,ut+.24,j+q,.23,.23,.025,Math.PI/2,"wheel");M("metal",K+.28,ut+.15,j+.15,.035,.3,.035);const xt=[];for(const q of[13,37])for(let H=0;H<16;H++){const mt=(v[0]-C[0])/65,dt=(v[1]-C[1])/65;for(const Q of[H/16,(H+1)/16]){const lt=(Q-.5)*10;xt.push(C[0]+mt*q+dt*lt,e(C[0],C[1])+6.8-Math.sin(Q*Math.PI)*.65,C[1]+dt*q-mt*lt)}const J=(H+.5)/16,at=(J-.5)*10;M("bulb",C[0]+mt*q+dt*at,e(C[0],C[1])+6.65-Math.sin(J*Math.PI)*.65,C[1]+dt*q-mt*at,.12,.18,.12,0,"sphere")}const Ct=new _e;Ct.setAttribute("position",new $t(xt,3)),n.add(new Do(Ct,new Vs({color:"#383d36"})));const Lt=new Tt(v[0]-C[0],v[1]-C[1]).normalize(),Yt=[];for(const q of[-1,1])for(let H=0;H<3;H++){const mt=-20+H*38,dt=C[0]+Lt.x*mt+Lt.y*5.6*q,J=C[1]+Lt.y*mt-Lt.x*5.6*q,at=e(dt,J);if(M("concrete",dt,at+4.6,J,.18,9.2,.18),M("metal",dt,at+8.2,J,1.15,.09,.12),H<2)for(let Q=0;Q<2;Q++)for(let lt=0;lt<10;lt++)for(const R of[lt/10,(lt+1)/10])Yt.push(dt+Lt.x*38*R+Lt.y*Q*.38,at+8.4-Math.sin(R*Math.PI)*.65,J+Lt.y*38*R-Lt.x*Q*.38)}const ot=new _e;ot.setAttribute("position",new $t(Yt,3)),n.add(new Do(ot,new Vs({color:"#343d3c",transparent:!0,opacity:.65})));for(const q of a.values()){const H=mi(q.items,!1);if(!H)continue;H.computeBoundingSphere();const mt=new xe(H,q.type==="wall"?r:o);mt.castShadow=!0,mt.receiveShadow=!0,n.add(mt),q.items.forEach(dt=>dt.dispose()),N.chunks++}for(const q of l.values()){const H=new On(q.geometry==="cylinder"?_:q.geometry==="sphere"?p:q.geometry==="wheel"?x:m,g[q.material],q.items.length);for(let mt=0;mt<q.items.length;mt++){const[dt,J,at,Q,lt,R,yt]=q.items[mt];f.set(dt,J,at),u.set(Q,lt,R),h.setFromAxisAngle(d,yt),c.compose(f,h,u),H.setMatrixAt(mt,c)}H.instanceMatrix.needsUpdate=!0,H.computeBoundingSphere(),H.castShadow=!0,H.receiveShadow=!0,n.add(H)}k.sort((q,H)=>Math.hypot(q[0]-C[0],q[2]-C[1])-Math.hypot(H[0]-C[0],H[2]-C[1]));for(const q of k.filter((H,mt)=>mt%4===0).slice(0,8)){const H=new u1("#ffbd76",0,16,1.7);H.position.set(...q),n.add(H),V.push(H)}const pt=new We;pt.name="Illustrative road-adjacent infill",n.add(pt);const vt=F3(t),Ut=new Map;for(let q=0;q<vt.length;q++){const H=vt[q],mt=e(H.x,H.z),dt=5.8+Math.floor(De(q+58)*3)*3.05,J=new nn(H.w,dt,H.d).toNonIndexed();J.translate(H.x,mt+dt/2,H.z),T(J,fo[Math.floor(De(q+78)*fo.length)]);const at=new nn(H.w+.12,.25,H.d+.12).toNonIndexed();at.translate(H.x,mt+dt+.125,H.z),T(at,ws[Math.floor(De(q+84)*ws.length)]);const Q=Math.floor(H.x/350)+":"+Math.floor(H.z/350);Ut.has(Q)||Ut.set(Q,{walls:[],roofs:[]}),Ut.get(Q).walls.push(J),Ut.get(Q).roofs.push(at)}for(const q of Ut.values())for(const H of["walls","roofs"]){const mt=new xe(mi(q[H]),H==="walls"?r:o);mt.castShadow=!0,mt.receiveShadow=!0,pt.add(mt),q[H].forEach(dt=>dt.dispose())}return N.illustrativeBuildings=vt.length,{stats:N,street:C,target:v,infill:pt,get infillVisible(){return pt.visible},setInfillVisible(q){pt.visible=!!q},update(q,H,mt){s.value=Math.pow(1-ve.clamp(mt,0,1),2),g.shop.emissiveIntensity=s.value*.65,g.bulb.emissiveIntensity=.35+s.value*2,g.sign&&(g.sign.emissiveIntensity=.2+s.value*1.3),g.menu&&(g.menu.emissiveIntensity=.2+s.value*.8);for(const dt of V)dt.intensity=s.value*14}}}function F3(i){if(!i.land?.length)return[];const t=40,e=new Map,n=new Map,s=h=>{let f=1/0,u=1/0,d=-1/0,g=-1/0;for(let x=0;x<h.length;x+=2)f=Math.min(f,h[x]),u=Math.min(u,h[x+1]),d=Math.max(d,h[x]),g=Math.max(g,h[x+1]);return[f,u,d,g]},r=(h,f)=>{for(let u=Math.floor(h[0]/t);u<=Math.floor(h[2]/t);u++)for(let d=Math.floor(h[1]/t);d<=Math.floor(h[3]/t);d++)f(u+":"+d)},o=(h,f,u)=>r(f,d=>{h.has(d)||h.set(d,[]),h.get(d).push(u)}),a=(h,f,u)=>{let d=!1;for(let g=0,x=u.length-2;g<u.length;x=g,g+=2){const p=u[g],m=u[g+1],_=u[x],M=u[x+1];m>f!=M>f&&h<(_-p)*(f-m)/(M-m)+p&&(d=!d)}return d};for(const h of i.land)o(n,s(h),h);const l=(h,f)=>(n.get(Math.floor(h/t)+":"+Math.floor(f/t))||[]).some(u=>a(h,f,u));for(const h of i.buildings){const f=s(h[0]);o(e,[f[0]-3,f[1]-3,f[2]+3,f[3]+3],{bbox:[f[0]-3,f[1]-3,f[2]+3,f[3]+3]})}for(const h of[...i.parks||[],...i.water||[],...i.quays||[]]){const f=s(h);o(e,[f[0]-4,f[1]-4,f[2]+4,f[3]+4],{bbox:[f[0]-4,f[1]-4,f[2]+4,f[3]+4]})}for(const[h,f]of i.roads)for(let u=0;u<h.length-2;u+=2){const d=[Math.min(h[u],h[u+2])-f/2-2,Math.min(h[u+1],h[u+3])-f/2-2,Math.max(h[u],h[u+2])+f/2+2,Math.max(h[u+1],h[u+3])+f/2+2];o(e,d,{bbox:d,road:[h[u],h[u+1],h[u+2],h[u+3],f]})}const c=[];for(let h=0;h<i.roads.length;h++){const f=h*1597%i.roads.length,[u,d,g]=i.roads[f];if(!(d<4||d>24||/foot|path|steps|motorway/.test(g)))for(let x=0;x<u.length-2;x+=2){const p=u[x+2]-u[x],m=u[x+3]-u[x+1],_=Math.hypot(p,m);if(!(_<25))for(let M=12;M<_-10;M+=24)for(const y of[-1,1]){const T=h*17+x+M+y,A=8+De(T)*7,C=8+De(T+3)*9,v=d/2+12+De(T+5)*12,b=u[x]+p*M/_+m/_*v*y,F=u[x+1]+m*M/_-p/_*v*y;if(b<-2450||b>2600||F<-1650||F>2400||Math.hypot(b+53,F-490)<420)continue;const P=[b-A/2-2,F-C/2-2,b+A/2+2,F+C/2+2];let D=!0;for(const k of[P[0],b,P[2]])for(const V of[P[1],F,P[3]])l(k,V)||(D=!1);if(D&&(r(P,k=>{for(const V of e.get(k)||[]){const N=V.bbox;if(!(N[0]>P[2]||N[2]<P[0]||N[1]>P[3]||N[3]<P[1]))if(V.road){const[I,U,W,K,j]=V.road,ut=W-I,xt=K-U,Ct=Math.max(0,Math.min(1,((b-I)*ut+(F-U)*xt)/(ut*ut+xt*xt)));Math.hypot(b-I-ut*Ct,F-U-xt*Ct)<Math.hypot(A+4,C+4)/2+j/2+2&&(D=!1)}else D=!1}}),!!D&&(c.push({x:b,z:F,w:A,d:C,illustrative:!0}),o(e,P,{bbox:P}),c.length>=1500)))return c}}}return c}function O3(i){const t={sun:{value:new O(-.45,.75,.3)},day:{value:1},time:{value:0},sunset:{value:0}},e=new fn({side:vn,depthWrite:!1,toneMapped:!1,uniforms:t,vertexShader:`
      varying vec3 direction;
      void main() {
        direction=position;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }
    `,fragmentShader:`
      varying vec3 direction;
      uniform vec3 sun;
      uniform float day,time,sunset;
      float hash(vec2 p) {
        return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);
      }
      float noise(vec2 p){
        vec2 i=floor(p),f=fract(p);
        f=f*f*(3.-2.*f);
        return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
      }
      float fbm(vec2 p){
        float n=0.,a=.5;
        for(int i=0; i<7; i++){
          n+=a*noise(p);
          p=mat2(1.6,-1.2,1.2,1.6)*p;
          a*=.5;
        }
        return n;
      }
      void main(){
        vec3 d=normalize(direction);
        float h=max(d.y,0.);
        vec3 blue=mix(vec3(.58,.75,.85),vec3(.008,.065,.34),pow(h,.25));
        vec3 dusk=mix(vec3(.95,.30,.095),vec3(.065,.09,.25),pow(h,.37));
        vec3 c=mix(blue,dusk,sunset);
        c=mix(vec3(.0018,.0035,.013)+vec3(.002,.004,.012)*h,c,day);
        float alignment=max(dot(d,normalize(sun)),0.);
        float glow=pow(alignment,24.);
        c+=vec3(1.,.40,.12)*glow*(.10+.35*sunset)*day;
        float disc=smoothstep(.99963,.99985,alignment);
        c+=vec3(1.,.75,.38)*disc*day*2.;
        vec2 p=d.xz/(.16+max(d.y,0.))*3.8+vec2(time*.0006,0.);
        float broad=fbm(p*.64);
        float billow=fbm(p*1.8+vec2(broad*2.));
        float body=broad*.72+billow*.28;
        float cloud=smoothstep(.43-fwidth(body),.72+fwidth(body),body);
        cloud*=smoothstep(.015,.09,d.y)*(1.-smoothstep(.65,.98,d.y));
        float edge=smoothstep(.43,.68,body);
        vec3 lit=mix(vec3(.42,.54,.69),vec3(.86,.91,.95),edge);
        lit=mix(lit,vec3(.98,.56,.25)*( .55+.45*edge),sunset*.85);
        c=mix(c,lit*mix(.008,1.,day*day),cloud*.82);
        vec3 moonDirection=normalize(vec3(.45,.50,-.35));
        float moon=smoothstep(.99958,.99978,dot(d,moonDirection));
        float halo=pow(max(dot(d,moonDirection),0.),160.);
        vec2 sp=vec2(atan(d.z,d.x),asin(clamp(d.y,-1.,1.)))*220.;
        vec2 cell=floor(sp);
        float star=step(.997,hash(cell))*(1.-smoothstep(0.,.14,length(fract(sp)-.5)));
        star*=smoothstep(.04,.2,d.y);
        c+=(vec3(.45,.60,.85)*moon+vec3(.015,.025,.05)*halo+vec3(.65,.75,1.)*star)*(1.-day)*(1.-cloud);
        gl_FragColor=vec4(c,1.);
        #include <colorspace_fragment>
      }
    `}),n=new xe(new Ws(3e5,32,20),e);return n.frustumCulled=!1,n.renderOrder=-10,i.add(n),{update(s,r,o,a,l){n.position.copy(a.position),t.time.value=s,t.day.value=r,t.sunset.value=o,t.sun.value.copy(l)}}}function zi(i,t="./",e=globalThis.document?.baseURI||"http://localhost/"){return new URL(i.replace(/^\.?\//,""),new URL(t,e)).href}new TextEncoder;const z3=new TextDecoder,Pc="$jcp1";function B3(i){const t=i instanceof Uint8Array?i:new Uint8Array(i);if(t.length<8||t[0]!==74||t[1]!==67||t[2]!==80||t[3]!==49)throw Error("Unsupported compact data version");const e=new DataView(t.buffer,t.byteOffset,t.byteLength).getUint32(4,!0),n=8+e;if(n>t.length)throw Error("Truncated compact header");const s=JSON.parse(z3.decode(t.subarray(8,n)));let r=n;function o(l){if(Array.isArray(l))return l.map(o);if(l&&typeof l=="object"){if(Object.hasOwn(l,Pc)){const c=l[Pc];if(Array.isArray(c)){const[d,g]=c;if(d==="negativeZero")return-0;if(d==="object")return Object.fromEntries(g.map(([x,p])=>[x,o(p)]));throw Error("Invalid compact marker")}const h=c;if(!Number.isSafeInteger(h)||h<4||h>t.length-r)throw Error("Invalid compact reference");const f=[0,0],u=[];for(let d=0;d<h;d++){let g=0,x=1,p;do{if(r>=t.length||x>34359738368)throw Error("Truncated compact coordinate");p=t[r++],g+=p%128*x,x*=128}while(p>=128);const m=g%2?-(g+1)/2:g/2;f[d%2]+=m,u.push(f[d%2]/10)}return u}return Object.fromEntries(Object.entries(l).map(([c,h])=>[c,o(h)]))}return l}const a=o(s);if(r!==t.length)throw Error("Unexpected trailing compact coordinates");return a}async function k3(i){let t=i instanceof Uint8Array?i:new Uint8Array(i);if(t[0]===31&&t[1]===139){if(!("DecompressionStream"in globalThis))throw Error("This browser requires native gzip decompression for compact map data");t=new Uint8Array(await new Response(new Blob([t]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer())}return B3(t)}async function qo(i,t){const e=await fetch(t||i);if(!e.ok)throw Error(`Map data unavailable: ${e.status}`);return t?k3(await e.arrayBuffer()):e.json()}async function V3(){return qo(zi("city.json","./"),zi("city.jcp.gz","./"))}const G3=Object.freeze({10:[.09,.175,.105],20:[.2,.285,.145],30:[.245,.335,.175],40:[.28,.345,.18],50:[.32,.335,.3],60:[.27,.285,.26],70:[.72,.73,.7],80:[.055,.18,.19],90:[.23,.32,.22],95:[.14,.245,.18],100:[.31,.335,.25]});function H3(i){if(!i||i.encoding!=="rle-u16le-u8-base64")throw new Error("Unsupported WorldCover encoding");const{width:t,height:e,bounds:n}=i;if(!Number.isInteger(t)||!Number.isInteger(e)||t<1||e<1||t>4096||e>4096||t*e>1e7||!Array.isArray(n)||n.length!==4||!n.every(Number.isFinite)||n[0]>=n[2]||n[1]>=n[3])throw new Error("Invalid WorldCover extent");const s=globalThis.atob(i.data),r=new Uint8Array(t*e);if(s.length%3)throw new Error("Truncated WorldCover runs");let o=0;for(let a=0;a<s.length;a+=3){const l=s.charCodeAt(a)|s.charCodeAt(a+1)<<8,c=s.charCodeAt(a+2);if(!l||o+l>r.length)throw new Error("Invalid WorldCover run");r.fill(c,o,o+l),o+=l}if(o!==r.length)throw new Error("Incomplete WorldCover raster");return r}function W3(i,t=[126.526,33.518]){const e=H3(i),n=new Uint8Array(e.length*4),s=new Uint8Array(256*4);for(const[u,d]of Object.entries(G3)){const g=Number(u)*4;for(let x=0;x<3;x++)s[g+x]=Math.round(d[x]*255);s[g+3]=255}const r=new Uint32Array(s.buffer),o=new Uint32Array(n.buffer);for(let u=0;u<e.length;u++)o[u]=r[e[u]];const a=new ks(n,i.width,i.height,bn);a.magFilter=Ke,a.minFilter=Ii,a.generateMipmaps=!0,a.unpackAlignment=1,a.needsUpdate=!0;const[l,c,h,f]=i.bounds;return{texture:a,classAt(u,d){const g=u/92800+t[0],x=t[1]-d/110900;if(g<l||g>=h||x<=c||x>f)return 0;const p=Math.floor((g-l)/(h-l)*i.width),m=Math.floor((f-x)/(f-c)*i.height);return e[m*i.width+p]||0},origin:new Tt((l-t[0])*92800,(t[1]-f)*110900),size:new Tt((h-l)*92800,(f-c)*110900)}}function X3(i,t,e,n){const s=[];for(let r=0,o=i.length-1;r<i.length;o=r++){const a=i[o],l=i[r],c=n?a[t]>=e:a[t]<=e,h=n?l[t]>=e:l[t]<=e;if(c!==h){const f=(e-a[t])/(l[t]-a[t]);s.push([a[0]+(l[0]-a[0])*f,a[1]+(l[1]-a[1])*f])}h&&s.push(l)}return s}function q3(i,t,e,n,s){for(const[r,o,a]of[[0,t,!0],[0,n,!1],[1,e,!0],[1,s,!1]])if(i=X3(i,r,o,a),i.length<3)return[];return i}function Dc(i,t,e,n,s,r){const o=[],a=l=>(l[0]-t)/n+(l[1]-e)/s-1;for(let l=0,c=i.length-1;l<i.length;c=l++){const h=i[c],f=i[l],u=a(h),d=a(f),g=r?u>=0:u<=0,x=r?d>=0:d<=0;if(g!==x){const p=u/(u-d);o.push([h[0]+(f[0]-h[0])*p,h[1]+(f[1]-h[1])*p])}x&&o.push(f)}return o}function ol(i,t,e,n=[]){const s=[],r=i.width/(i.nx-1),o=i.depth/(i.nz-1);for(const a of t){const l=a.map(g=>g[0]),c=a.map(g=>g[1]),h=Math.max(0,Math.floor((Math.min(...l)-i.x)/r)),f=Math.min(i.nx-2,Math.floor((Math.max(...l)-i.x)/r)),u=Math.max(0,Math.floor((Math.min(...c)-i.z)/o)),d=Math.min(i.nz-2,Math.floor((Math.max(...c)-i.z)/o));for(let g=u;g<=d;g++)for(let x=h;x<=f;x++){const p=i.x+x*r,m=i.z+g*o,_=q3(a,p,m,p+r,m+o);if(_.length<3)continue;const M=_.reduce((T,A)=>T+A[0],0)/_.length,y=_.reduce((T,A)=>T+A[1],0)/_.length;if(!n.some(T=>M>=T.x&&M<=T.x+T.width&&y>=T.z&&y<=T.z+T.depth))for(const T of[Dc(_,p,m,r,o,!1),Dc(_,p,m,r,o,!0)])for(let A=1;A<T.length-1;A++){const C=T[0],v=T[A],b=T[A+1],F=(v[0]-C[0])*(b[1]-C[1])-(v[1]-C[1])*(b[0]-C[0]);if(!(Math.abs(F)<1e-5))for(const P of F>0?[C,b,v]:[C,v,b])s.push(P[0],e(P[0],P[1]),P[1])}}}return s}function Y3(i,t,e={value:0}){return i.onBeforeCompile=n=>{n.uniforms.finishEvidence=e,n.vertexShader=`varying vec3 finishPosition;
`+n.vertexShader,n.vertexShader=n.vertexShader.replace("#include <begin_vertex>",`#include <begin_vertex>
finishPosition=position;`),n.fragmentShader=`varying vec3 finishPosition;uniform float finishEvidence;
`+n.fragmentShader,n.fragmentShader=n.fragmentShader.replace("#include <color_fragment>",`#include <color_fragment>
      float detailFilter=1.-smoothstep(.16,1.2,max(length(dFdx(finishPosition.xz)),length(dFdy(finishPosition.xz))));
      float grain=fract(sin(dot(floor(finishPosition.xz*7.),vec2(127.1,311.7)))*43758.5453)-.5;
      float weather=sin(finishPosition.x*.21)*sin(finishPosition.z*.17)*.025;
      diffuseColor.rgb*=1.+(grain*.13*detailFilter+weather)*(1.-finishEvidence);
    `)},i.customProgramCacheKey=()=>`regional-${t}-finish-v1`,i}function j3(i,t,e=18e3){const n=[],s=[],r=[],o=[];for(const[c,h,f]of i||[]){if(!/^(primary|secondary|tertiary|residential|unclassified)$/.test(f)||h<6)continue;let u=0;for(let d=2;d<c.length;d+=2){const g=c[d-2],x=c[d-1],p=c[d]-g,m=c[d+1]-x,_=Math.hypot(p,m);if(_<.1)continue;const M=-m/_*h/2,y=p/_*h/2,T=Math.ceil(_/45);for(let A=0;A<T&&n.length/3<e;A++){let V=function(I,U,W,K){const j=n.length/3;for(const[ut,xt]of[[0,I],[0,U],[1,I],[1,U]]){const Ct=ut+xt<=1?k[0]+(k[2]-k[0])*ut+(k[1]-k[0])*xt:k[3]+(k[1]-k[3])*(1-ut)+(k[2]-k[3])*(1-xt);n.push(b+(P-b)*ut+M*(1-2*xt),Ct+.32,F+(D-F)*ut+y*(1-2*xt)),s.push(...W),r.push(K?u+_*(C+(v-C)*ut):-1)}o.push(j,j+2,j+1,j+1,j+2,j+3)};var l=V;const C=A/T,v=(A+1)/T,b=g+p*C,F=x+m*C,P=g+p*v,D=x+m*v,k=[t(b+M,F+y),t(b-M,F-y),t(P+M,D+y),t(P-M,D-y)],N=.13/h;V(.025,.025+N,[.58,.57,.49],!1),V(.975-N,.975,[.58,.57,.49],!1),h>=7&&V(.5-.055/h,.5+.055/h,[.7,.62,.35],!0)}u+=_}}const a=new _e;return a.setAttribute("position",new $t(n,3)),a.setAttribute("color",new $t(s,3)),a.setAttribute("stripeAlong",new $t(r,1)),a.setIndex(o),a.computeVertexNormals(),a}function Z3(i){const t=new Gt({vertexColors:!0,roughness:1,transparent:!0,opacity:.8,depthWrite:!1,side:Fe});return t.onBeforeCompile=e=>{e.uniforms.finishEvidence=i,e.vertexShader=`attribute float stripeAlong;varying float paintAlong;varying vec3 paintWorld;
`+e.vertexShader,e.vertexShader=e.vertexShader.replace("#include <begin_vertex>",`#include <begin_vertex>
paintAlong=stripeAlong;paintWorld=(modelMatrix*vec4(position,1.)).xyz;`),e.fragmentShader=`varying float paintAlong;varying vec3 paintWorld;uniform float finishEvidence;
`+e.fragmentShader,e.fragmentShader=e.fragmentShader.replace("#include <color_fragment>",`#include <color_fragment>
      float visibility=(1.-smoothstep(450.,1500.,distance(cameraPosition,paintWorld)))*(1.-finishEvidence);
      if(paintAlong>=0.)visibility*=1.-smoothstep(.47,.51,fract(paintAlong/9.));
      diffuseColor.a*=visibility;
    `)},t.customProgramCacheKey=()=>"regional-road-paint-v1",t}function po(i,t){const e=Math.sin(i*127.1+t*311.7)*43758.5453;return e-Math.floor(e)}function Vh(i){const t=new Map;for(const[e,n]of i||[])for(let s=2;s<e.length;s+=2){const r=[e[s-2],e[s-1],e[s],e[s+1],n/2];for(let o=Math.floor((Math.min(r[0],r[2])-n)/40);o<=Math.floor((Math.max(r[0],r[2])+n)/40);o++)for(let a=Math.floor((Math.min(r[1],r[3])-n)/40);a<=Math.floor((Math.max(r[1],r[3])+n)/40);a++){const l=o+","+a;t.has(l)||t.set(l,[]),t.get(l).push(r)}}return t}function Gh(i,t,e,n,s,r){const o=s-e,a=r-n,l=ve.clamp(((i-e)*o+(t-n)*a)/(o*o+a*a||1),0,1);return Math.hypot(i-e-o*l,t-n-a*l)}function Lc(i,t,e){let n=1/0;for(let s=0;s<e.length;s+=2){const r=(s+2)%e.length;n=Math.min(n,Gh(i,t,e[s],e[s+1],e[r],e[r+1]))}return n}function K3(i,t,e,n,s=160){const r=Xo(i.buildings||[]),o=Vh(i.roads),a=[],l=new Set;for(const c of i.parks||[]){const h=c.filter((m,_)=>_%2===0),f=c.filter((m,_)=>_%2===1),u=Math.min(...h),d=Math.max(...h),g=Math.min(...f),x=Math.max(...f),p=Math.min(800,Math.ceil((d-u)*(x-g)/70));for(let m=0;m<p&&a.length<s;m++){const _=u+po(m+1,u)*(d-u),M=g+po(g,m+3)*(x-g),y=4.5+po(_,M)*5.5,T=y*.45,A=Math.floor(_/6)+","+Math.floor(M/6);if(l.has(A))continue;let C=Lc(_,M,c)>T;const v=new Set,b=new Set;for(let F=Math.floor((_-T)/40);F<=Math.floor((_+T)/40);F++)for(let P=Math.floor((M-T)/40);P<=Math.floor((M+T)/40);P++){const D=F+","+P;for(const k of r.get(D)||[])v.add(k);for(const k of o.get(D)||[])b.add(k)}for(const[F]of v)if(ii(_,M,F)||Lc(_,M,F)<T){C=!1;break}for(const[F,P,D,k,V]of b)if(Gh(_,M,F,P,D,k)<T+V+.6){C=!1;break}for(let F=0;F<9&&C;F++){const P=_+(F?Math.cos(F*Math.PI/4)*T:0),D=M+(F?Math.sin(F*Math.PI/4)*T:0),k=Math.floor(P/40)+","+Math.floor(D/40);if(!n(P,D,c)||!e(P,D)){C=!1;break}for(const[V]of r.get(k)||[])if(ii(P,D,V)){C=!1;break}for(const[V,N,I,U,W]of o.get(k)||[]){const K=I-V,j=U-N,ut=ve.clamp(((P-V)*K+(D-N)*j)/(K*K+j*j||1),0,1);if(Math.hypot(P-V-K*ut,D-N-j*ut)<W+.6){C=!1;break}}}C&&(l.add(A),a.push([_,t(_,M),M,y,po(M,_)]))}}return a}function J3(i,t,e){const n=new We;n.name="mapped-park-canopies";const s=new On(new Fi(1,1),t,i.length*3),r=new On(new en(.16,.29,1,6),e,i.length),o=new Ne,a=new oe;i.forEach(([c,h,f,u,d],g)=>{for(let x=0;x<3;x++){const p=d*6.28+x*2.09;o.position.set(c+Math.cos(p)*u*.11,h+u*(.56+x*.09),f+Math.sin(p)*u*.11),o.rotation.set(d*.3,p,d*.25),o.scale.set(u*(.21+d*.04),u*(.27+x*.015),u*(.2+(1-d)*.05)),o.updateMatrix(),s.setMatrixAt(g*3+x,o.matrix),a.setHSL(.22+d*.06,.19+d*.11,.23+d*.07-x*.012),s.setColorAt(g*3+x,a)}o.position.set(c,h+u*.28,f),o.rotation.set(0,d*6,0),o.scale.set(1,u*.56,1),o.updateMatrix(),r.setMatrixAt(g,o.matrix)}),s.receiveShadow=r.receiveShadow=!0,s.castShadow=r.castShadow=!1;const l=new On(new Fi(1,0),t,i.length*3);return l.instanceMatrix=s.instanceMatrix,l.instanceColor=s.instanceColor,l.receiveShadow=!0,l.visible=!1,l.name="distant-park-crowns",s.name="near-park-crowns",s.computeBoundingSphere(),l.computeBoundingSphere(),n.userData.canopyBounds=s.boundingSphere.clone(),n.add(s,l,r),n}const Hh={orchard:6714699,farmland:8947043,vineyard:7565903,beach:13090201,runway:5594200,taxiway:7501418,pier:9475468,harbour:5864315};function yn(i,t){const e=Math.sin(i*127.1+t*311.7)*43758.5453;return e-Math.floor(e)}function $3(i){if(i.rings?.length||!i.line||!Number.isFinite(i.width)||i.width<=0||i.widthEstimated)return i;const t=i.line,e=[],n=[];for(let s=0;s<t.length;s+=2){const r=Math.max(0,s-2),o=Math.min(t.length-2,s+2),a=t[o]-t[r],l=t[o+1]-t[r+1],c=Math.hypot(a,l);if(!c)continue;const h=-l/c*i.width/2,f=a/c*i.width/2;e.push(t[s]+h,t[s+1]+f),n.unshift(t[s]-h,t[s+1]-f)}return{...i,rings:[[...e,...n]]}}function Yo(i){const t=i.rings?.[0]||i.line||[];let e=1/0,n=1/0,s=-1/0,r=-1/0;for(let o=0;o<t.length;o+=2)e=Math.min(e,t[o]),s=Math.max(s,t[o]),n=Math.min(n,t[o+1]),r=Math.max(r,t[o+1]);return[e,n,s,r]}function No(i,t,e){return!!e.rings?.length&&ii(i,t,e.rings[0])&&!e.rings.slice(1).some(n=>ii(i,t,n))}function Q3(i,t){if(!i.line||!(i.width>0))return null;const e=[],n=[];let s=0;for(let o=0;o<i.line.length-2;o+=2){const a=i.line[o],l=i.line[o+1],c=i.line[o+2]-a,h=i.line[o+3]-l,f=Math.hypot(c,h);if(!f)continue;const u=-h/f,d=c/f,g=Math.ceil(f/8),x=i.width/2;for(let p=0;p<g;p++)for(let m=0;m<2;m++){const _=p/g,M=(p+1)/g,y=-x+m*x,T=y+x;for(const[A,C]of[[_,y],[_,T],[M,y],[M,y],[_,T],[M,T]]){const v=a+c*A+u*C,b=l+h*A+d*C;e.push(v,t(v,b)+.24,b),n.push(s+f*A,C,x)}}s+=f}if(t.grids){const o=[];for(let l=0;l<e.length;l+=9)o.push([[e[l],e[l+2]],[e[l+3],e[l+5]],[e[l+6],e[l+8]]]);const a=[];for(let l=0;l<t.grids.length;l++)a.push(...ol(t.grids[l],o,(c,h)=>t(c,h)+.32,t.grids.slice(0,l)));e.length=n.length=0,e.push(...a);for(let l=0;l<e.length;l+=3){const c=e[l],h=e[l+2];let f=1/0,u=0,d=0,g=0;for(let x=0;x<i.line.length-2;x+=2){const p=i.line[x],m=i.line[x+1],_=i.line[x+2]-p,M=i.line[x+3]-m,y=Math.hypot(_,M),T=ve.clamp(((c-p)*_+(h-m)*M)/(y*y),0,1),A=Math.hypot(c-p-_*T,h-m-M*T);A<f&&(f=A,u=g+T*y,d=(-(c-p)*M+(h-m)*_)/y),g+=y}n.push(u,d,i.width/2)}}const r=new _e;return r.setAttribute("position",new $t(e,3)),r.setAttribute("surfaceUV",new $t(n,3)),r.computeVertexNormals(),r.userData.length=s,r}function tg(i,t,e=12e3){if(i.kind==="runway"&&i.line)return Q3(i,t);const n=(i.rings||[]).filter(T=>T.length>=6&&T.every(Number.isFinite));if(!n.length)return null;const s=n.map(T=>{const A=[];for(let C=0;C<T.length;C+=2)A.push(new Tt(T[C],T[C+1]));return A}),r=s.flat(),o=In.triangulateShape(s[0],s.slice(1)),a=[],l=o.map(T=>T.map(A=>r[A]));if(i.kind==="beach"&&t.grids){const T=l.map(A=>A.map(C=>[C.x,C.y]));for(let A=0;A<t.grids.length;A++)a.push(...ol(t.grids[A],T,(C,v)=>t(C,v)+.12,t.grids.slice(0,A)));l.length=0}const c=i.kind==="runway"?20:i.kind==="beach"?25:70;for(;l.length;){const[T,A,C]=l.pop(),v=T.distanceTo(A),b=A.distanceTo(C),F=C.distanceTo(T);if(Math.max(v,b,F)>c&&a.length/3+l.length*3<e-12){const D=T.clone().add(A).multiplyScalar(.5),k=A.clone().add(C).multiplyScalar(.5),V=C.clone().add(T).multiplyScalar(.5);l.push([T,D,V],[D,A,k],[V,k,C],[D,k,V]);continue}const P=(A.x-T.x)*(C.y-T.y)-(A.y-T.y)*(C.x-T.x)>0?[T,C,A]:[T,A,C];for(const D of P)a.push(D.x,(i.kind==="pier"?Math.max(.8,t(D.x,D.y)):t(D.x,D.y))+.075,D.y)}if(!a.length)return null;const h=new _e;h.setAttribute("position",new $t(a,3)),h.computeVertexNormals();let f=1,u=0,d=0;const g=n[0];for(let T=0;T<g.length;T+=2){const A=(T+2)%g.length,C=g[A]-g[T],v=g[A+1]-g[T+1],b=Math.hypot(C,v);b>d&&(d=b,f=C/b,u=v/b)}const x=[],p=[];for(let T=0;T<g.length;T+=2)x.push(g[T]*f+g[T+1]*u),p.push(-g[T]*u+g[T+1]*f);const m=Math.min(...x),_=Math.max(...x),M=(Math.min(...p)+Math.max(...p))/2,y=[];for(let T=0;T<a.length;T+=3)y.push(a[T]*f+a[T+2]*u-m,-a[T]*u+a[T+2]*f-M,(Math.max(...p)-Math.min(...p))/2);return h.setAttribute("surfaceUV",new $t(y,3)),h.userData.length=_-m,h}function eg(i){const t=new Gt({color:Hh[i]||8949879,roughness:1,polygonOffset:!0,polygonOffsetFactor:-1,polygonOffsetUnits:-1});return t.onBeforeCompile=e=>{e.vertexShader=`attribute vec3 surfaceUV;varying vec3 cropUV;varying vec3 cropWorld;
`+e.vertexShader,e.vertexShader=e.vertexShader.replace("#include <begin_vertex>",`#include <begin_vertex>
cropUV=surfaceUV;cropWorld=(modelMatrix*vec4(position,1.)).xyz;`),e.fragmentShader=`varying vec3 cropUV;varying vec3 cropWorld;
`+e.fragmentShader,e.fragmentShader=e.fragmentShader.replace("#include <color_fragment>",`#include <color_fragment>
   float cropPixel=max(length(dFdx(cropWorld.xz)),length(dFdy(cropWorld.xz)));
   float cropFilter=1.-smoothstep(.3,3.,cropPixel);
   float rowPattern=sin(cropWorld.x*.9+cropWorld.z*.19)*.055*cropFilter;
   diffuseColor.rgb*=1.+rowPattern+sin(cropWorld.x*.033)*sin(cropWorld.z*.037)*.025;
   ${i==="runway"?"float paintAA=max(fwidth(cropUV.y),.05);float centerPaint=(1.-smoothstep(.38-paintAA,.38+paintAA,abs(cropUV.y)))*step(.45,fract(cropUV.x/32.));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.89,.89,.82),max(centerPaint*.9,1.-smoothstep(.65-paintAA,.65+paintAA,abs(abs(cropUV.y)-(cropUV.z-1.1)))));":""}
  `)},t.customProgramCacheKey=()=>`mapped-${i}-surface-v2`,t}function ng(i,t,e,n,s=180){const[r,o,a,l]=Yo(i),c=[];if(!Number.isFinite(r)||a-r>2e3||l-o>2e3)return c;const h=yn(r,o),f=7+h*2,u=(d,g)=>{for(const[x]of n.get(Math.floor(d/40)+","+Math.floor(g/40))||[])if(ii(d,g,x))return!0;return!1};for(let d=o+f*.5;d<l&&c.length<s;d+=f)for(let g=r+f*.5;g<a&&c.length<s;g+=f){const x=g+(yn(g,d)-.5)*.7,p=d+(yn(d,g)-.5)*.7,m=1.7;[[-m,-m],[-m,m],[m,-m],[m,m],[0,0]].some(([_,M])=>!No(x+_,p+M,i)||!e(x+_,p+M)||u(x+_,p+M))||c.push([x,t(x,p),p,2.5+yn(x,p)*.7])}return c}function ig(i,t,e){const n=new We;n.name="sourced-jeju-landscape",i.add(n);let s=[],r=new Map,o=new Map,a=new O(1/0,0,0),l=!1,c=()=>0;const h=new Map,f=new We;n.add(f);const u=new Fi(1,1),d=new nn(1,1,1),g=new en(.11,.18,1,5),x=new On(u,new Gt({color:16777215,roughness:1}),1400),p=new On(g,new Gt({color:7300433,roughness:1}),1400),m=new On(d,new Gt({color:5133646,roughness:1}),1800);n.add(x,p,m),x.count=p.count=m.count=0;const _=new We;_.name="mapped-runway-edge-lights",n.add(_);const M=new Ne,y=new oe;function T(b,F,P,D,k,V,N,I=0){b.count>=b.instanceMatrix.count||(M.position.set(F,P,D),M.rotation.set(0,I,0),M.scale.set(k,V,N),M.updateMatrix(),b.setMatrixAt(b.count++,M.matrix))}function A(){for(const b of[...f.children])b.geometry.dispose(),f.remove(b)}function C(b,F,P=2){for(const[D,k,V,N,I]of o.get(Math.floor(b/40)+","+Math.floor(F/40))||[]){const U=V-D,W=N-k,K=ve.clamp(((b-D)*U+(F-k)*W)/(U*U+W*W||1),0,1);if(Math.hypot(b-D-U*K,F-k-W*K)<I+P)return!1}return!0}function v(b,F){return!(r.get(Math.floor(b/40)+","+Math.floor(F/40))||[]).some(([P])=>ii(b,F,P))}return{root:n,setClassSampler(b){c=b,a.x=1/0},setData(b){s=(b?.features||[]).map($3).filter(V=>V.rings?.length&&V.sourceOSM).sort((V,N)=>["runway","taxiway","beach","pier","orchard","vineyard","farmland"].indexOf(V.kind)-["runway","taxiway","beach","pier","orchard","vineyard","farmland"].indexOf(N.kind)),A();for(const V of[..._.children])V.geometry.dispose(),V.material.dispose(),_.remove(V);const F=[];for(const V of s.filter(N=>N.kind==="runway"&&N.line&&N.width>0))for(let N=0;N<V.line.length-2;N+=2){const I=V.line[N+2]-V.line[N],U=V.line[N+3]-V.line[N+1],W=Math.hypot(I,U),K=Math.max(1,Math.ceil(W/45));for(let j=0;j<=K;j++)for(const ut of[-1,1]){const xt=V.line[N]+I*j/K-U/W*(V.width/2-1)*ut,Ct=V.line[N+1]+U*j/K+I/W*(V.width/2-1)*ut;F.push(xt,t(xt,Ct)+.8,Ct)}}const P=new _e;P.setAttribute("position",new $t(F,3)),_.add(new xh(P,new Q0({color:16770212,size:3,sizeAttenuation:!0,transparent:!0,opacity:0,depthWrite:!1,blending:Oa}))),a.x=1/0;const D=new Map,k={runway:4e4,taxiway:4e3,beach:16e3,pier:8e3,orchard:24e3,vineyard:2e3,farmland:35e3};for(const V of s){if(!Hh[V.kind]||V.kind==="harbour"||(k[V.kind]||0)<3)continue;const N=tg(V,t,Math.min(V.kind==="runway"?14e3:V.kind==="beach"?350:700,k[V.kind]));N&&(k[V.kind]-=N.attributes.position.count,D.has(V.kind)||D.set(V.kind,[]),D.get(V.kind).push(N))}for(const[V,N]of D){h.has(V)||h.set(V,eg(V));const I=mi(N);N.forEach(W=>W.dispose());const U=new xe(I,h.get(V));U.name="mapped-"+V,U.receiveShadow=!0,f.add(U)}},setObstacles(b,F){r=Xo(b),o=Vh(F),a.x=1/0},setEvidence(b){l=b,n.visible=!b},update(b,F=1){for(const D of _.children)D.material.opacity=Math.max(0,1-F)*.92;if(!b||l||a.distanceTo(b.position)<90)return;a.copy(b.position),x.count=p.count=m.count=0;const P=b.position.y-t(b.position.x,b.position.z);if(P<420){const D=s.filter(k=>k.kind==="orchard"||k.kind==="vineyard").map(k=>({feature:k,bounds:Yo(k)})).map(k=>({...k,distance:Math.hypot(Math.max(k.bounds[0]-b.position.x,0,b.position.x-k.bounds[2]),Math.max(k.bounds[1]-b.position.z,0,b.position.z-k.bounds[3]))})).filter(k=>k.distance<1100).sort((k,V)=>k.distance-V.distance).slice(0,24);for(const{feature:k}of D){for(const[N,I,U,W]of ng(k,t,e,r,120))C(N,U)&&(y.setHSL(.24+yn(N,U)*.055,.28,.22+yn(U,N)*.055),x.setColorAt(x.count,y),T(x,N,I+W*.68,U,W*.52,W*.48,W*.5,yn(N,U)*6.28),T(p,N,I+W*.27,U,1,W*.54,1));const V=k.rings[0];for(let N=0;N<V.length;N+=2){const I=(N+2)%V.length,U=V[I]-V[N],W=V[I+1]-V[N+1],K=Math.hypot(U,W),j=Math.ceil(K/1.7);if(!(K>800))for(let ut=0;ut<j;ut++){const xt=(ut+.5)/j,Ct=V[N]+U*xt,Lt=V[N+1]+W*xt;!e(Ct,Lt)||!C(Ct,Lt,1)||!v(Ct,Lt)||T(m,Ct,t(Ct,Lt)+.34,Lt,K/j*.96,.55+yn(Ct,Lt)*.18,.5,-Math.atan2(W,U))}}}}if(P<16e3){const D=new O;b.getWorldDirection(D);const k=D.y<-.08?Math.min(3e4,P/-D.y):0,V=b.position.x+D.x*k,N=b.position.z+D.z*k,I=47,U=1100;for(let W=Math.floor((N-U)/I)*I;W<N+U&&x.count<1300;W+=I)for(let K=Math.floor((V-U)/I)*I;K<V+U&&x.count<1300;K+=I){const j=K+(yn(K,W)-.5)*26,ut=W+(yn(W,K)-.5)*26;if(c(j,ut)!==10||!e(j,ut)||!C(j,ut,6)||!v(j,ut))continue;const xt=t(j,ut),Ct=6+yn(j,ut)*4;y.setHSL(.29+yn(j,ut)*.035,.25,.16+yn(ut,j)*.055),x.setColorAt(x.count,y),T(x,j,xt+Ct*.65,ut,Ct*.58,Ct*.52,Ct*.55,yn(j,ut)*6.28),T(p,j,xt+Ct*.28,ut,1,Ct*.56,1)}}for(const D of[x,p,m])D.instanceMatrix.needsUpdate=!0,D.instanceColor&&(D.instanceColor.needsUpdate=!0),D.computeBoundingSphere()},dispose(){A();for(const b of _.children)b.geometry.dispose(),b.material.dispose();for(const b of h.values())b.dispose();for(const b of[x,p,m])b.geometry.dispose(),b.material.dispose(),b.dispose();i.remove(n)}}}function Ic(i,t,e,n,s=[]){for(let r=0;r<13;r++){const o=i+(r?Math.cos(r*Math.PI/6)*16:0),a=t+(r?Math.sin(r*Math.PI/6)*16:0);if(n(o,a)||!No(o,a,e)||s.some(l=>No(o,a,l)))return!1}return!0}function Uc(i,t,e=[]){const[n,s,r,o]=Yo(i);if(!Number.isFinite(n)||r-n>2e4||o-s>2e4)return null;const a=[];for(let c=1;c<8;c++)for(let h=1;h<8;h++){const f=new Tt(n+(r-n)*c/8,s+(o-s)*h/8);Ic(f.x,f.y,i,t,e)&&a.push(f)}const l=[];for(let c=0;c<a.length;c++)for(let h=c+1;h<a.length;h++){const f=a[c],u=a[h],d=f.distanceTo(u);d>=100&&d<=650&&l.push({a:f,b:u,length:d})}for(const{a:c,b:h,length:f}of l.sort((u,d)=>d.length-u.length)){let u=!0;for(let d=0;d<=f;d+=4){const g=d/f;if(!Ic(c.x+(h.x-c.x)*g,c.y+(h.y-c.y)*g,i,t,e)){u=!1;break}}if(u)return{a:c,b:h,length:f,sourceOSM:i.sourceOSM,feature:i}}return null}function sg(){const i=new We;i.name="representative-harbour-vessel";const t=new qs;t.moveTo(-2.4,11),t.lineTo(-3,6),t.lineTo(-2.8,-8),t.lineTo(0,-13),t.lineTo(2.8,-8),t.lineTo(3,6),t.lineTo(2.4,11),t.closePath();const e=new Ir(t,{depth:2.1,bevelEnabled:!0,bevelThickness:.25,bevelSize:.2,bevelSegments:1,steps:1});e.rotateX(-Math.PI/2);const n=new xe(e,new Gt({color:3361625,roughness:.5}));i.add(n);const s=new xe(new Ls(4.8,2.3,7.8,2,.2),new Gt({color:13158327,roughness:.6}));s.position.set(0,3,1.5),i.add(s);const r=new xe(new nn(4.85,.7,5),new Gt({color:3560806,roughness:.23,metalness:.2}));r.position.set(0,3.35,1.5),i.add(r);const o=new xe(new nn(4.9,.18,8),new Gt({color:11712423,roughness:.9}));o.position.set(0,4.25,1.5),i.add(o);const a=new xe(new en(.06,.08,3,6),new Gt({color:10594719,roughness:.6}));a.position.set(0,5.8,1.8),i.add(a);const l=new fn({transparent:!0,depthWrite:!1,side:Fe,uniforms:{phase:{value:0},day:{value:1},motion:{value:0}},vertexShader:"varying vec2 wakeUV;void main(){wakeUV=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",fragmentShader:"varying vec2 wakeUV;uniform float phase,day,motion;void main(){float spread=.1+wakeUV.y*.37;float edge=1.-smoothstep(spread-.04,spread+.04,abs(wakeUV.x-.5));float bands=.5+.5*sin(wakeUV.y*48.-phase*2.);float alpha=edge*(1.-wakeUV.y)*(.10+bands*.05)*motion;gl_FragColor=vec4(vec3(.60,.73,.70)*(.06+.94*day),alpha);}"}),c=new xe(new Un(20,40),l);return c.rotation.x=-Math.PI/2,c.position.set(0,.06,-28),i.add(c),i}function rg(i,t){const e=new We;e.name="sourced-harbour-landmarks",i.add(e);let n=null,s=null,r=0,o=!1;function a(){e.traverse(l=>{l.geometry?.dispose(),l.material?.dispose()}),e.clear(),n=null,s=null}return{root:e,setData(l){a();const c=l?.features||[],h=c.filter(f=>f.kind==="pier");for(const f of c.filter(u=>u.kind==="harbour"&&u.sourceOSM)){if(s=Uc(f,t,h),!s){const[u,d,g,x]=Yo(f),p=260,m={...f,rings:[[u-p,d-p,g+p,d-p,g+p,x+p,u-p,x+p]]};s=Uc(m,t,h)}if(s)break}s&&(n=sg(),e.add(n))},setEvidence(l){o=l,e.visible=!l},update(l,c,h,f){if(!n||o)return;const u=s.a.clone().add(s.b).multiplyScalar(.5);if(e.visible=!f||Math.hypot(f.position.x-u.x,f.position.z-u.y)<8500,!e.visible)return;const d=globalThis.matchMedia?.("(prefers-reduced-motion: reduce)").matches;d||(r+=Math.min(l,.1)*1.4/s.length);const g=r%2,x=g<=1?g:2-g,p=s.b.x-s.a.x,m=s.b.y-s.a.y;n.position.set(s.a.x+p*x,-.65,s.a.y+m*x),n.rotation.y=Math.atan2(p,m)+Math.floor(r)*Math.PI+ve.smoothstep(r%1,.94,1)*Math.PI;const _=n.children.at(-1);_.material.uniforms.phase.value=c,_.material.uniforms.day.value=h;const M=Math.sin(n.rotation.y),y=Math.cos(n.rotation.y);let T=!0;for(const A of[15,30,48])for(const C of[-10,0,10]){const v=n.position.x+y*C-M*A,b=n.position.z-M*C-y*A;(t(v,b)||!No(v,b,s.feature))&&(T=!1)}_.material.uniforms.motion.value=d||!T?0:1},dispose(){a(),i.remove(e)}}}const La=Object.freeze({height:3775441,levels:14395978,unknown:9739419}),og={grey:"#808080",gray:"#808080",dark_grey:"#55595b",light_grey:"#babdbc",brown:"#80624c",red:"#a55343",green:"#5b7259",blue:"#607b91",white:"#deded6",black:"#363b3d",beige:"#c6bda7",yellow:"#c9bc78",orange:"#bb7950",silver:"#a7adac"};function fr(i){const t=parseFloat(String(i??""));return Number.isFinite(t)&&t>0?t:0}function Nc(i){const t=fr(i);return/(?:feet|foot|ft|′|')/i.test(String(i))?t*.3048:/cm/i.test(String(i))?t*.01:t}function fi(i,t,e){return i[t]??i[e]}const Ia=new Map;function Fc(i){return Ia.has(i)||Ia.set(i,new oe(i)),Ia.get(i)}function Oc(i,t){if(!i)return Fc(t);const e=String(i).split(";")[0].trim().toLowerCase(),n=/^#[0-9a-f]{3}([0-9a-f]{3})?$/i.test(e)?e:oe.NAMES[e]??og[e];return Fc(n??t)}function Wh([i,t,e,n,s={}]){const r=["w1577671881","w1577671882"].includes(s.sourceOSM),o=r?38:fr(fi(s,"building:levels","levels")),a=n==="height"||n==="levels"||n==="unknown"?n:fr(t)?"height":o?"levels":"unknown",l=String(fi(s,"roof:shape","roofShape")||"flat").toLowerCase(),h=["mansard","gambrel","onion","half-hipped","side_hipped","gabled","gable","hipped","pyramidal","skillion","shed","dome","round"].includes(l)?l:"flat",f=Nc(fi(s,"roof:height","roofHeight"))||fr(fi(s,"roof:levels","roofLevels"))*3,u=fr(t)||Nc(s.height),d=typeof s.wsfMeanM=="number"&&Number.isFinite(s.wsfMeanM)&&s.wsfMeanM>=2.5&&s.wsfMeanM<=35?s.wsfMeanM:0;let g=a==="height"?u||6:a==="levels"?o?o*3+f:u||6:d||6;const x=[1/0,1/0,-1/0,-1/0];for(let b=0;b<i.length;b+=2)x[0]=Math.min(x[0],i[b]),x[1]=Math.min(x[1],i[b+1]),x[2]=Math.max(x[2],i[b]),x[3]=Math.max(x[3],i[b+1]);const p=h==="flat"?0:Math.min(f||Math.min(g*.23,(x[2]-x[0])*.22,(x[3]-x[1])*.22),Math.max(.1,g-.5));a==="levels"&&o&&!f&&(g+=p);const m=String(fi(s,"building:use","use")||e||"yes"),_=["industrial","warehouse","shed","greenhouse","hangar","garage","garages"].includes(m),M={brick:11966336,concrete:12172469,stone:9738383,wood:10851450,glass:9218994},y={metal:8226700,tile:9133388,roof_tiles:9133388,slate:5332328,concrete:9804692,grass:6387536,thatch:10196331},T=[13157039,12367526,13749952,11844018,12365465,11186860,12959410],A=Math.abs(Math.round(i[0]*13+i[1]*29)),C=Oc(r?"#5c8585":fi(s,"building:colour","wallColor"),M[fi(s,"building:material","material")]||(_?11844024:m==="house"||m==="detached"?13486009:T[A%T.length])),v=Oc(r?"#7c8e91":fi(s,"roof:colour","roofColor"),y[fi(s,"roof:material","roofMaterial")]||(h==="flat"?[9607829,10725020,11710624,8296080,8491675,12631985][A%6]:6647929));return{use:m,curtainWall:r,areaEstimated:a==="unknown"&&!!d,profile:_?"utility":/^(apartments|dormitory|residential)$/.test(m)?"apartments":/^(hotel|commercial|retail|office|supermarket)$/.test(m)?"commercial":/^(house|detached|terrace|bungalow)$/.test(m)?"house":"neutral",source:a,sourceCode:a==="height"?2:a==="levels"?1:0,totalHeight:g,roofRise:p,eaves:g-p,roofShape:h,wall:C,roof:v,levels:o,storeyHeight:o?Math.max(.7,(g-p)/o):3.1,windowUse:r?2:_?0:1}}function ag(i,t,e){const n=[[],[]];for(let s=0;s<2;s++)for(let r=0;r<i.length;r++){const o=i[r],a=i[(r+1)%i.length],l=o[t]-e,c=a[t]-e;if((s===0?l<=1e-8:l>=-1e-8)&&n[s].push(o),l*c<-1e-12){const f=l/(l-c);n[s].push({x:o.x+(a.x-o.x)*f,z:o.z+(a.z-o.z)*f,u:o.u+(a.u-o.u)*f,v:o.v+(a.v-o.v)*f})}}return n.filter(s=>s.length>=3)}function lg(i,t,e){const n=t[0];if(!n||n.length<6)return null;const s=Wh(t);if(s.roofRise===0)return cg(i,t,e,s);const r=[],o=[];let a=1,l=0,c=0;for(let I=0;I<n.length;I+=2){const U=(I+2)%n.length,W=n[U]-n[I],K=n[U+1]-n[I+1],j=W*W+K*K;if(j>c){c=j;const ut=Math.sqrt(j);a=W/ut,l=K/ut}o.push(e(n[I],n[I+1])),r.push(new Tt(n[I],-n[I+1]))}const h=Math.min(...o),f=Math.max(...o),u=f,d=(I,U)=>({x:I,z:U,u:I*a+U*l,v:-I*l+U*a}),g=[];let x=1/0,p=-1/0,m=1/0,_=-1/0;for(let I=0;I<n.length;I+=2){const U=d(n[I],n[I+1]);g.push(U),x=Math.min(x,U.u),p=Math.max(p,U.u),m=Math.min(m,U.v),_=Math.max(_,U.v)}const M=(x+p)/2,y=(m+_)/2,T=Math.max(.01,(p-x)/2),A=Math.max(.01,(_-m)/2);function C(I){const U=Math.abs(I.u-M)/T,W=Math.abs(I.v-y)/A;switch(s.roofShape){case"gabled":case"gable":return Math.max(0,1-W);case"skillion":case"shed":return ve.clamp((I.v-m)/(_-m||1),0,1);case"hipped":case"side_hipped":return Math.max(0,Math.min(1-W,(I.u-x)/A,(p-I.u)/A));case"half-hipped":return Math.max(0,Math.min(1-W,.55+Math.min(I.u-x,p-I.u)/A));case"pyramidal":return Math.max(0,Math.min(1-U,1-W));case"mansard":return Math.max(0,Math.min(1,(1-Math.max(U,W))/.45));case"gambrel":return Math.max(0,W<.5?1-W*.45:(1-W)*1.55);case"onion":return Math.pow(Math.max(0,1-Math.sqrt(U*U+W*W)),.6);case"dome":return Math.sqrt(Math.max(0,1-U*U-W*W));case"round":return Math.sqrt(Math.max(0,1-W*W));default:return 0}}const v=I=>u+s.eaves+s.roofRise*C(I),b={source:s.sourceCode,base:u,storey:s.storeyHeight,use:s.windowUse};function F(I,U,W,K,j,ut,xt){const Ct=i.positions.length/3;return i.positions.push(I,U,W),i.normals.push(K,j,ut),i.colors.push(xt.r,xt.g,xt.b),i.evidence.push(b.source),i.facade.push(b.base,b.storey,b.use),Ct}function P(I,U,W){const K=v(I),j=v(U),ut=v(W);let xt=(j-K)*(W.z-I.z)-(U.z-I.z)*(ut-K),Ct=(U.z-I.z)*(W.x-I.x)-(U.x-I.x)*(W.z-I.z),Lt=(U.x-I.x)*(ut-K)-(j-K)*(W.x-I.x);if(Ct<0){const pt=U;return U=W,W=pt,P(I,U,W)}const Yt=Math.hypot(xt,Ct,Lt)||1,ot=F(I.x,K,I.z,xt/Yt,Ct/Yt,Lt/Yt,s.roof);F(U.x,j,U.z,xt/Yt,Ct/Yt,Lt/Yt,s.roof),F(W.x,ut,W.z,xt/Yt,Ct/Yt,Lt/Yt,s.roof),i.indices.push(ot,ot+1,ot+2)}const D=(t[4]?.holes||[]).filter(I=>I.length>=6&&I.every(Number.isFinite)),k=D.map(I=>{const U=[];for(let W=0;W<I.length;W+=2)U.push(new Tt(I[W],-I[W+1]));return U}),V=[g.slice(),...D.map(I=>{const U=[];for(let W=0;W<I.length;W+=2)U.push(d(I[W],I[W+1]));return U})];for(const I of V.slice(1))g.push(...I);const N=In.triangulateShape(r,k);if(s.roofRise===0){const I=i.positions.length/3;for(const U of g)F(U.x,u+s.totalHeight,U.z,0,1,0,s.roof);for(const[U,W,K]of N){const j=r[U],ut=r[W],xt=r[K],Ct=(ut.x-j.x)*(xt.y-j.y)-(ut.y-j.y)*(xt.x-j.x);i.indices.push(I+U,I+(Ct<0?K:W),I+(Ct<0?W:K))}}else for(const I of N){let U=[I.map(W=>g[W])];for(const[W,K]of[["u",M],["v",y],...s.roofShape==="hipped"||s.roofShape==="side_hipped"?[["u",x+A],["u",p-A]]:[]])U=U.flatMap(j=>ag(j,W,K));for(const W of U)for(let K=1;K<W.length-1;K++)P(W[0],W[K],W[K+1])}for(const[I,U]of V.entries()){let W=0;for(let K=0;K<U.length;K++){const j=U[K],ut=U[(K+1)%U.length];W+=j.x*ut.z-ut.x*j.z}for(let K=0;K<U.length;K++){const j=U[K],ut=U[(K+1)%U.length],xt=ut.x-j.x,Ct=ut.z-j.z,Lt=Math.hypot(xt,Ct);if(!Lt)continue;const Yt=(W>0?1:-1)*(I?-1:1),ot=Ct/Lt*Yt,pt=-xt/Lt*Yt,vt=[0,1];if(s.roofRise>0)for(const[Ut,q]of[["u",M],["v",y],...s.roofShape==="hipped"||s.roofShape==="side_hipped"?[["u",x+A],["u",p-A]]:[]]){const H=(q-j[Ut])/(ut[Ut]-j[Ut]);H>1e-6&&H<1-1e-6&&vt.push(H)}vt.sort((Ut,q)=>Ut-q);for(let Ut=1;Ut<vt.length;Ut++){const q=d(j.x+xt*vt[Ut-1],j.z+Ct*vt[Ut-1]),H=d(j.x+xt*vt[Ut],j.z+Ct*vt[Ut]),mt=F(q.x,h-.7,q.z,ot,0,pt,s.wall);F(q.x,v(q),q.z,ot,0,pt,s.wall),F(H.x,h-.7,H.z,ot,0,pt,s.wall),F(H.x,v(H),H.z,ot,0,pt,s.wall),Yt>0?i.indices.push(mt,mt+1,mt+2,mt+2,mt+1,mt+3):i.indices.push(mt,mt+2,mt+1,mt+2,mt+3,mt+1)}}}return s}function cg(i,t,e,n){const s=t[0],r=[],o=[];let a=0;for(let p=0;p<s.length;p+=2){r.push(new Tt(s[p],-s[p+1])),o.push(e(s[p],s[p+1]));const m=(p+2)%s.length;a+=s[p]*s[m+1]-s[m]*s[p+1]}const l=Math.min(...o),c=Math.max(...o),h=c+n.totalHeight;function f(p,m,_,M,y,T,A){const C=i.positions.length/3;return i.positions.push(p,m,_),i.normals.push(M,y,T),i.colors.push(A.r,A.g,A.b),i.evidence.push(n.sourceCode),i.facade.push(c,n.storeyHeight,n.windowUse),C}const u=(t[4]?.holes||[]).filter(p=>p.length>=6&&p.every(Number.isFinite)),d=u.map(p=>{const m=[];for(let _=0;_<p.length;_+=2)m.push(new Tt(p[_],-p[_+1]));return m}),g=[...r,...d.flat()],x=i.positions.length/3;for(const p of g)f(p.x,h,-p.y,0,1,0,n.roof);for(const[p,m,_]of In.triangulateShape(r,d)){const M=g[p],y=g[m],T=g[_],A=(y.x-M.x)*(T.y-M.y)-(y.y-M.y)*(T.x-M.x);i.indices.push(x+p,x+(A<0?_:m),x+(A<0?m:_))}for(const[p,m]of[s,...u].entries()){const _=m;let M=a;if(p){M=0;for(let y=0;y<_.length;y+=2){const T=(y+2)%_.length;M+=_[y]*_[T+1]-_[T]*_[y+1]}}for(let y=0;y<_.length;y+=2){const T=(y+2)%_.length,A=_[T]-_[y],C=_[T+1]-_[y+1],v=Math.hypot(A,C);if(!v)continue;const b=(M>0?1:-1)*(p?-1:1),F=C/v*b,P=-A/v*b,D=f(_[y],l-.7,_[y+1],F,0,P,n.wall);f(_[y],h,_[y+1],F,0,P,n.wall),f(_[T],l-.7,_[T+1],F,0,P,n.wall),f(_[T],h,_[T+1],F,0,P,n.wall),b>0?i.indices.push(D,D+1,D+2,D+2,D+1,D+3):i.indices.push(D,D+2,D+1,D+2,D+3,D+1)}}return n}function hg(i,t){const e=new We;e.name="near-perimeter-detail",i.add(e);const n=new Set,s=new Map,r=new Ne,o=new O(1/0,0,0),a=new nn(1,1,1),l=new On(a,new Gt({color:12960951,roughness:.88}),12e3),c=new On(a,new Gt({color:3692389,metalness:.25,roughness:.25}),2400),h=(m,_=1800,M={})=>{const y=new On(a,new Gt({color:m,roughness:.78,...M}),_);return y.count=0,y.castShadow=!0,y.receiveShadow=!0,e.add(y),y},f=h(4738376),u=h(6846331),d=h(4548702),g=h(14204813,1200,{emissive:16760183,emissiveIntensity:0}),x=[f,u,d,g];l.castShadow=!0,l.receiveShadow=!0,c.material.emissive=new oe(15643248),e.add(l,c),l.count=c.count=0;function p(m,_,M,y,T,A,C,v){m.count>=m.instanceMatrix.count||(r.position.set(_,M,y),r.rotation.set(0,v,0),r.scale.set(T,A,C),r.updateMatrix(),m.setMatrixAt(m.count++,r.matrix))}return{has(m){return n.has(m)},add(m,_){s.set(m,_.buildings||[]),o.x=1/0},remove(m){s.delete(m),o.x=1/0},setEvidence(m){e.visible=!m},update(m,_=1){const M=Math.pow(1-ve.clamp(_,0,1),2);if(c.material.emissiveIntensity=M*.36,g.material.emissiveIntensity=M*.7,!m||!e.visible||o.distanceTo(m.position)<45)return;o.copy(m.position),l.count=c.count=0,x.forEach(A=>A.count=0);const y=n.size;n.clear();const T=[];if(m.position.y-t(m.position.x,m.position.z)<130)for(const A of s.values())for(const C of A){const v=C[0];let b=1/0;for(let F=0;F<v.length;F+=2)b=Math.min(b,Math.hypot(v[F]-m.position.x,v[F+1]-m.position.z));b<145&&T.push({entry:C,d:b})}for(const{entry:A}of T.sort((C,v)=>C.d-v.d).slice(0,32)){const C=c.count,v=A[0],b=Wh(A);if(b.curtainWall)continue;let F=0,P=-1/0;for(let D=0;D<v.length;D+=2){const k=(D+2)%v.length;F+=v[D]*v[k+1]-v[k]*v[D+1],P=Math.max(P,t(v[D],v[D+1]))}for(let D=0;D<v.length;D+=2){const k=(D+2)%v.length,V=v[k]-v[D],N=v[k+1]-v[D+1],I=Math.hypot(V,N);if(I<4||I>70)continue;const U=N/I*Math.sign(F),W=-V/I*Math.sign(F),K=-Math.atan2(N,V),j=(Yt,ot,pt,vt,Ut,q,H=.1)=>p(Yt,v[D]+V*ot+U*H,pt,v[D+1]+N*ot+W*H,vt,Ut,q,K);if(b.roofShape==="flat"&&j(l,.5,P+b.eaves-.15,I,.22,.18,.025),j(l,.5,P+.25,I,.35,.12,.03),!b.windowUse)continue;const ut=b.profile==="commercial",xt=b.profile==="apartments",Ct=Math.min(5,Math.floor(b.eaves/b.storeyHeight)),Lt=Math.max(1,Math.floor(I/(ut?4.2:3.5)));for(let Yt=0;Yt<Ct;Yt++)for(let ot=0;ot<Lt;ot++){const pt=(ot+.5)/Lt,vt=P+(Yt+.48)*b.storeyHeight;if(Yt===0&&ot===Math.floor(Lt/2)){j(f,pt,P+1.14,1.24,2.28,.15,.035),j(c,pt,P+1.1,1.05,2.1,.06,.13),j(u,pt+.4/I,P+1.08,.035,.28,.1,.22),ut&&(j(d,pt,P+2.5,Math.min(3.7,I/Lt),.18,1.15,.58),j(g,pt,P+1.9,.65,.12,.06,.19)),j(l,pt,P+2.22,1.4,.12,.45,.15);continue}const Ut=ut?Math.min(2.9,I/Lt-.5):1.55;if(j(f,pt,vt,Ut+.16,1.51,.09,.04),j(c,pt,vt,Ut,1.35,.06,.11),(Yt+ot)%3===0&&j(g,pt-.38/I,vt+.08,.43,1.15,.025,.16),(Yt+ot)%4===1){j(l,pt+1.1/I,vt-.57,.62,.42,.35,.3);for(let q=0;q<3;q++)j(u,pt+1.1/I,vt-.69+q*.1,.51,.025,.025,.49)}if(xt&&Yt>0){j(l,pt,vt-.86,2.5,.16,.95,.55),j(u,pt,vt-.35,2.5,.055,.05,1.02);for(const q of[-1,1])j(u,pt+q*1.17/I,vt-.59,.04,.5,.04,1.02)}ut&&Yt===0&&(j(d,pt,P+2.6,Math.min(3.7,I/Lt),.16,1.05,.52),j(u,pt,P+.16,Math.min(3,I/Lt),.16,.52,.25));for(const q of[-1,1]){const H=pt+q*.82/I;j(l,H,vt,.08,1.52,.16),j(l,pt,vt+q*.73,1.72,.1,q<0?.32:.16)}j(l,pt,vt,.055,1.4,.13,.15)}}if(b.roofShape==="flat"&&b.source!=="height"){let D=0,k=0;for(let N=0;N<v.length;N+=2)D+=v[N],k+=v[N+1];D/=v.length/2,k/=v.length/2,[[-1,-1],[1,-1],[-1,1],[1,1]].every(([N,I])=>ii(D+N,k+I,v)&&!(A[4]?.holes||[]).some(U=>ii(D+N,k+I,U)))&&(p(u,D,P+b.eaves+.18,k,1.2,.36,.8,0),p(l,D,P+b.eaves+.38,k,1.3,.07,.9,0))}c.count>C&&n.add(A)}for(const A of[l,c,...x])A.instanceMatrix.needsUpdate=!0,A.computeBoundingSphere();return y>0||n.size>0},dispose(){a.dispose(),l.material.dispose(),c.material.dispose(),x.forEach(m=>m.material.dispose()),i.remove(e)}}}const ug=-.7,zc=new WeakMap;function Bc(i,t,e){let n=zc.get(e);n||(n=So(e),zc.set(e,n));const s=.001;if(i<n[0]-s||i>n[2]+s||t<n[1]-s||t>n[3]+s)return!1;let r=!1;for(let o=0,a=e.length-2;o<e.length;a=o,o+=2){const l=e[o],c=e[o+1],h=e[a],f=e[a+1];if(i>=Math.min(l,h)-s&&i<=Math.max(l,h)+s&&t>=Math.min(c,f)-s&&t<=Math.max(c,f)+s){const u=h-l,d=f-c,g=u*u+d*d,x=i-l,p=t-c,m=x*d-p*u,_=x*u+p*d;if(g>0&&m*m<=g*s*s&&_>=0&&_<=g)return!0}c>t!=f>t&&i<(h-l)*(t-c)/(f-c)+l&&(r=!r)}return r}function So(i){const t=[1/0,1/0,-1/0,-1/0];for(let e=0;e<i.length;e+=2)t[0]=Math.min(t[0],i[e]),t[1]=Math.min(t[1],i[e+1]),t[2]=Math.max(t[2],i[e]),t[3]=Math.max(t[3],i[e+1]);return t}function fg(i){const t=new qs;t.moveTo(i[0],-i[1]);for(let e=2;e<i.length;e+=2)t.lineTo(i[e],-i[e+1]);return t.closePath(),t}function mo(i){return Number.isFinite(i)?i:0}function dg(i,t){const e=new We;e.name="Jeju province terrain and mapped buildings",i.add(e);const n=(t.terrain||[]).map(L=>({...L,heights:[...L.heights]})).sort((L,$)=>L.width/(L.nx-1)*(L.depth/(L.nz-1))-$.width/($.nx-1)*($.depth/($.nz-1))),s=t.contextLand||t.land||[],r=new Map,o=1e4;for(const L of n)for(let $=Math.floor(L.x/o);$<=Math.floor((L.x+L.width)/o);$++)for(let B=Math.floor(L.z/o);B<=Math.floor((L.z+L.depth)/o);B++){const w=$+","+B;r.has(w)||r.set(w,[]),r.get(w).push(L)}const a=t.boundary||t.land||[],l=new Set,c=new Map,h={terrainTriangles:0,tiles:0,buildings:0,tileRoads:0},f={value:0},u={time:{value:0},day:{value:1},sun:{value:new O(-.4,.8,.3)}};function d(L){return l.add(L),L}function g(L,$){for(const B of r.get(Math.floor(L/o)+","+Math.floor($/o))||[]){if(L<B.x||L>B.x+B.width||$<B.z||$>B.z+B.depth)continue;const w=(L-B.x)/B.width*(B.nx-1),S=($-B.z)/B.depth*(B.nz-1);if(w<0||S<0||w>B.nx-1||S>B.nz-1)continue;const z=Math.min(B.nx-2,Math.floor(w)),Z=Math.min(B.nz-2,Math.floor(S)),tt=mo(B.heights[Z*B.nx+z]),ct=mo(B.heights[Z*B.nx+z+1]),gt=mo(B.heights[(Z+1)*B.nx+z]),_t=mo(B.heights[(Z+1)*B.nx+z+1]),Dt=w-z,Bt=S-Z;return Math.max(.6,Dt+Bt<=1?tt+(ct-tt)*Dt+(gt-tt)*Bt:_t+(gt-_t)*(1-Dt)+(ct-_t)*(1-Bt))}return .6}g.grids=n;const x=s.map(So);a.map(So);const p=s.length?x.reduce((L,$)=>[Math.min(L[0],$[0]),Math.min(L[1],$[1]),Math.max(L[2],$[2]),Math.max(L[3],$[3])]):[-7e4,-8e4,7e4,6e4],m=new Tt(p[0]-2500,p[1]-2500),_=new Tt(p[2]-p[0]+5e3,p[3]-p[1]+5e3),M=384,y=new Uint8Array(M*M*4);function T(L,$,B,w){return B.some((S,z)=>L>=w[z][0]&&L<=w[z][2]&&$>=w[z][1]&&$<=w[z][3]&&Bc(L,$,S))}for(let L=0;L<M*M;L++)y[L*4+1]=255;function A(L,$){for(const B of L){const w=So(B),S=Math.max(0,Math.floor((w[1]-m.y)/_.y*(M-1))),z=Math.min(M-1,Math.ceil((w[3]-m.y)/_.y*(M-1)));for(let Z=S;Z<=z;Z++){const tt=m.y+Z/(M-1)*_.y,ct=[];for(let gt=0,_t=B.length-2;gt<B.length;_t=gt,gt+=2){const Dt=B[gt+1],Bt=B[_t+1];Dt>tt!=Bt>tt&&ct.push(B[gt]+(B[_t]-B[gt])*(tt-Dt)/(Bt-Dt))}ct.sort((gt,_t)=>gt-_t);for(let gt=0;gt<ct.length-1;gt+=2){const _t=Math.max(0,Math.ceil((ct[gt]-m.x)/_.x*(M-1))),Dt=Math.min(M-1,Math.floor((ct[gt+1]-m.x)/_.x*(M-1)));for(let Bt=_t;Bt<=Dt;Bt++)y[(Z*M+Bt)*4+$]=255}}}}A(a,0),A(s,2);for(const[L,$,B]of t.buildingClusters||[]){const w=(L-m.x)/_.x*(M-1),S=($-m.y)/_.y*(M-1),z=1-Math.exp(-B/22);for(let Z=-1;Z<=1;Z++)for(let tt=-1;tt<=1;tt++){const ct=Math.round(w)+tt,gt=Math.round(S)+Z;if(ct<0||gt<0||ct>=M||gt>=M)continue;const _t=Math.max(0,1-Math.hypot(ct-w,gt-S)/1.6),Dt=(gt*M+ct)*4+3;y[Dt]=Math.min(255,y[Dt]+Math.round(z*_t*170))}}for(const L of s)for(let $=0;$<L.length;$+=2){const B=($+2)%L.length,w=Math.hypot(L[B]-L[$],L[B+1]-L[$+1]),S=Math.max(1,Math.ceil(w/100));for(let z=0;z<=S;z++){const Z=L[$]+(L[B]-L[$])*z/S,tt=L[$+1]+(L[B+1]-L[$+1])*z/S,ct=Math.round((Z-m.x)/_.x*(M-1)),gt=Math.round((tt-m.y)/_.y*(M-1));for(let _t=-4;_t<=4;_t++)for(let Dt=-4;Dt<=4;Dt++){const Bt=ct+Dt,St=gt+_t;if(Bt<0||St<0||Bt>=M||St>=M)continue;const ht=Math.min(255,Math.round(Math.hypot(Dt*_.x/M,_t*_.y/M)/800*255)),It=(St*M+Bt)*4+1;y[It]=Math.min(y[It],ht)}}}const C=new ks(y,M,M,bn);C.minFilter=C.magFilter=Ke,C.needsUpdate=!0;const v=new ks(new Uint8Array([0,0,0,0]),1,1,bn);v.needsUpdate=!0;const b={worldCoverMap:{value:v},worldCoverOrigin:{value:new Tt},worldCoverSize:{value:new Tt(1,1)}};let F=null;const P=d(new Gt({color:16777215,roughness:1}));P.onBeforeCompile=L=>{L.uniforms.regionDay=u.day,Object.assign(L.uniforms,b),L.uniforms.regionMap={value:C},L.uniforms.mapOrigin={value:m},L.uniforms.mapSize={value:_},L.vertexShader=`varying vec3 geoPosition;varying vec3 geoNormal;
`+L.vertexShader,L.vertexShader=L.vertexShader.replace("#include <project_vertex>",`geoNormal=normalize(mat3(modelMatrix)*normal);geoPosition=(modelMatrix*vec4(transformed,1.)).xyz;
#include <project_vertex>`),L.fragmentShader=`varying vec3 geoPosition;varying vec3 geoNormal;uniform sampler2D regionMap;uniform vec2 mapOrigin,mapSize;uniform float regionDay;uniform sampler2D worldCoverMap;uniform vec2 worldCoverOrigin,worldCoverSize;
    float gh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
    float gn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(gh(i),gh(i+vec2(1,0)),f.x),mix(gh(i+vec2(0,1)),gh(i+vec2(1,1)),f.x),f.y);}
    `+L.fragmentShader,L.fragmentShader=L.fragmentShader.replace("#include <color_fragment>",`#include <color_fragment>
    vec2 p=geoPosition.xz;float h=geoPosition.y;
    float terrainPixel=max(length(dFdx(p)),length(dFdy(p)));
    float mediumFilter=1.-smoothstep(30.,180.,terrainPixel);
    float fineFilter=1.-smoothstep(8.,60.,terrainPixel);
    float field=gn(p*.0015)*.65+gn(p*.006)*.25*mediumFilter+gn(p*.017)*.1*fineFilter;
    float forest=smoothstep(90.,450.,h);
    vec3 farmland=mix(vec3(.22,.275,.15),vec3(.33,.35,.21),field);
    vec3 pine=mix(vec3(.085,.15,.105),vec3(.15,.225,.15),field);
    vec3 rock=mix(vec3(.205,.22,.205),vec3(.31,.305,.27),gn(p*.003));
    float steepness=1.-abs(normalize(geoNormal).y);
    float exposure=smoothstep(.10,.38,steepness)*smoothstep(80.,650.,h);
    exposure=max(exposure,smoothstep(1450.,1900.,h)*.70);
    exposure=max(exposure,(1.-smoothstep(5.,22.,h))*smoothstep(.12,.35,steepness)*.8);
    vec3 terrainColor=mix(mix(farmland,pine,forest),rock,exposure*.78);
    vec4 regionSample=texture2D(regionMap,(p-mapOrigin)/mapSize);float administrative=regionSample.r;float town=regionSample.a;
    float urbanTexture=gn(p*.018)*mediumFilter+(.5*(1.-mediumFilter));
    vec3 urbanTone=mix(vec3(.28,.295,.27),vec3(.46,.445,.39),urbanTexture);
    terrainColor=mix(terrainColor,urbanTone,town*.62);
    // Small illustrative domain distortion breaks the resampled pixel silhouette;
    // source class bytes and coastline geometry are never altered.
    vec2 coverWarp=vec2(gn(p*.021),gn(p*.021+vec2(37.2,81.5)))-.5;
    vec2 coverUV=(p-worldCoverOrigin+coverWarp*19.)/worldCoverSize;
    vec4 cover=texture2D(worldCoverMap,clamp(coverUV,0.,1.));
    float coverValid=cover.a*step(0.,coverUV.x)*step(0.,coverUV.y)*step(coverUV.x,1.)*step(coverUV.y,1.);
    float organic=gn(p*.012+coverWarp*.8)*.60+gn(p*.055)*.28*fineFilter;
    float granular=(gn(p*.23)-.5)*.055*(1.-smoothstep(1.,9.,terrainPixel));
    vec3 classifiedColor=cover.rgb*(.82+organic*.30+granular);
    float scrub=(gn(p*.038)-.5)*.055*fineFilter;
    classifiedColor+=vec3(scrub*.40,scrub,scrub*.26);
    float coastalWaterClass=step(cover.r+.055,min(cover.g,cover.b))*(1.-smoothstep(2.,14.,h));
    classifiedColor=mix(classifiedColor,vec3(.235,.27,.23)*(.9+organic*.2),coastalWaterClass*.9);
    classifiedColor=mix(classifiedColor,rock*(.91+gn(p*.08)*.12*fineFilter),exposure*.72);
    terrainColor=mix(terrainColor,classifiedColor,coverValid*.94);
    vec3 contextColor=mix(vec3(dot(terrainColor,vec3(.25,.6,.15))),terrainColor,.50)*.82;
    diffuseColor.rgb=mix(contextColor,terrainColor,smoothstep(.2,.8,administrative));`),L.fragmentShader=L.fragmentShader.replace("#include <emissivemap_fragment>",`#include <emissivemap_fragment>
vec2 villageUV=(geoPosition.xz-mapOrigin)/mapSize;float villages=texture2D(regionMap,villageUV).a;totalEmissiveRadiance+=vec3(.7,.39,.13)*villages*.15*(1.-regionDay);`)},P.customProgramCacheKey=()=>"coast-terrain-organic-v3";function D(L,$,B,w=!1){const S=new xe($,B);return S.castShadow=w,S.receiveShadow=!0,L.add(S),S}function k(L,$,B,w=!1){if(!$.length)return;const S=$.map(Z=>{const tt=Z.index?Z.toNonIndexed():Z.clone();return tt.deleteAttribute("uv"),tt}),z=mi(S);return S.forEach(Z=>Z.dispose()),$.forEach(Z=>Z.dispose()),D(L,z,B,w)}const V=[];for(const L of s){if(L.length<6)continue;const $=new Hs(fg(L));$.rotateX(-Math.PI/2),$.translate(0,.4,0),V.push($)}k(e,V,P);const N=s.flatMap(L=>{const $=[];for(let B=0;B<L.length;B+=2)$.push(new Tt(L[B],L[B+1]));return In.triangulateShape($,[]).map(B=>B.map(w=>[$[w].x,$[w].y]))});for(let L=0;L<n.length;L++){const $=n[L],B=n.slice(0,L),w=ol($,N,g,B);if(!w.length)continue;const S=new _e;S.setAttribute("position",new $t(w,3)),S.computeVertexNormals();const z=D(e,S,P);z.name="coast-clipped-dem",h.terrainTriangles+=w.length/9}const I=d(new fn({uniforms:{...u,geoMap:{value:C},mapOrigin:{value:m},mapSize:{value:_}},vertexShader:`varying vec3 world;
  #include <common>
  #include <logdepthbuf_pars_vertex>
  void main(){vec4 p=modelMatrix*vec4(position,1.);world=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;
  #include <logdepthbuf_vertex>
  }`,fragmentShader:`varying vec3 world;uniform float time,day;uniform vec3 sun;uniform sampler2D geoMap;uniform vec2 mapOrigin,mapSize;
  #include <common>
  #include <logdepthbuf_pars_fragment>
  float wh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
  float wn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(wh(i),wh(i+vec2(1,0)),f.x),mix(wh(i+vec2(0,1)),wh(i+vec2(1,1)),f.x),f.y);}
  void main(){
  #include <logdepthbuf_fragment>
  vec2 p=world.xz;float dist=length(cameraPosition-world);float footprint=max(length(dFdx(p)),length(dFdy(p)));
  float ripple=wn(p*.024+vec2(time*.04,time*.02));float waveFilter=1.-smoothstep(6.,45.,footprint);vec3 n=normalize(vec3((ripple-.5)*waveFilter*.035,1.,(wn(p*.027-time*.025)-.5)*waveFilter*.035));
  vec3 v=normalize(cameraPosition-world);float fres=.025+.975*pow(1.-max(dot(v,n),0.),5.);vec2 uv=(p-mapOrigin)/mapSize;float coastDistance=texture2D(geoMap,clamp(uv,0.,1.)).g;float shelf=(1.-smoothstep(.03,.65,coastDistance));
  vec3 col=mix(vec3(.008,.042,.115),vec3(.025,.165,.18),shelf*.78);float dusk=1.-smoothstep(.2,.6,sun.y);vec3 reflected=mix(vec3(.12,.23,.34),vec3(.32,.18,.16),dusk*.55);col=mix(col,reflected,fres*.65);
  float spec=pow(max(dot(n,normalize(v+sun)),0.),65.);col+=vec3(1.,.65,.3)*spec*.3;col+=(ripple-.5)*waveFilter*vec3(.008,.014,.017);float nearCoast=(1.-smoothstep(.015,.10,coastDistance))*(1.-smoothstep(700.,2500.,dist));
  float shoreWave=pow(.5+.5*sin(coastDistance*510.-time*.7+wn(p*.009)*.6),10.);
  col+=vec3(.018,.028,.025)*shoreWave*nearCoast*waveFilter;
  col*=.018+.982*day;gl_FragColor=vec4(col,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  }`})),U=D(e,new Un(6e5,6e5),I);U.rotation.x=-Math.PI/2,U.position.y=ug;const W=d(new Gt({color:7830387,roughness:1,side:Fe}));Y3(W,"road",f);const K=d(Z3(f)),j=d(new Vs({color:12104865,transparent:!0,opacity:.45}));function ut(L){const $=[];for(const[w]of L||[])for(let S=2;S<w.length;S+=2){const z=w[S-2],Z=w[S-1],tt=w[S],ct=w[S+1],gt=Math.max(1,Math.ceil(Math.hypot(tt-z,ct-Z)/120));for(let _t=0;_t<gt;_t++){const Dt=z+(tt-z)*_t/gt,Bt=Z+(ct-Z)*_t/gt,St=z+(tt-z)*(_t+1)/gt,ht=Z+(ct-Z)*(_t+1)/gt;$.push(Dt,g(Dt,Bt)+2,Bt,St,g(St,ht)+2,ht)}}const B=new _e;return B.setAttribute("position",new $t($,3)),B}const xt=new Do(ut(t.roads),j);e.add(xt),j.onBeforeCompile=L=>{L.uniforms.regionDay=u.day,L.uniforms.regionMap={value:C},L.uniforms.mapOrigin={value:m},L.uniforms.mapSize={value:_},L.vertexShader=`varying vec3 routeWorld;
`+L.vertexShader,L.vertexShader=L.vertexShader.replace("#include <begin_vertex>",`#include <begin_vertex>
routeWorld=(modelMatrix*vec4(position,1.)).xyz;`),L.fragmentShader=`varying vec3 routeWorld;uniform float regionDay;uniform sampler2D regionMap;uniform vec2 mapOrigin,mapSize;
`+L.fragmentShader,L.fragmentShader=L.fragmentShader.replace("#include <color_fragment>",`#include <color_fragment>
      float routePopulation=texture2D(regionMap,(routeWorld.xz-mapOrigin)/mapSize).a;
      diffuseColor.rgb=mix(vec3(.75,.43,.16),diffuseColor.rgb,regionDay);
      diffuseColor.a*=mix(.12+routePopulation*.88,1.,regionDay);
    `)},j.customProgramCacheKey=()=>"mapped-overview-day-night-v1";const Ct=[];for(const L of a)for(let $=0;$<L.length;$+=2){const B=($+2)%L.length,w=L[$],S=L[$+1],z=L[B],Z=L[B+1];Ct.push(w,g(w,S)+6,S,z,g(z,Z)+6,Z)}const Lt=new _e;Lt.setAttribute("position",new $t(Ct,3)),e.add(new Do(Lt,d(new Vs({color:15063465,transparent:!0,opacity:.4}))));const Yt=d(new Q0({color:16762741,size:1.5,sizeAttenuation:!1,transparent:!0,opacity:0,depthWrite:!1})),ot=[];for(const[L,$,B]of t.buildingClusters||[])B>=4&&ot.push(L,g(L,$)+5,$);const pt=new _e;pt.setAttribute("position",new $t(ot,3)),e.add(new xh(pt,Yt));const vt=d(new Gt({color:16777215,vertexColors:!0,roughness:.85}));vt.onBeforeCompile=L=>{L.uniforms.regionDay=u.day,L.uniforms.heightSourceMode=f,L.uniforms.directColor={value:new oe(La.height)},L.uniforms.levelsColor={value:new oe(La.levels)},L.uniforms.unknownColor={value:new oe(La.unknown)},L.vertexShader=`attribute float roofElevation;varying float roofLine;attribute float heightEvidence;attribute vec3 facadeInfo;varying float evidence;varying vec3 facadeParams;varying vec3 facadeWorld;varying vec3 facadeNormal;
`+L.vertexShader,L.vertexShader=L.vertexShader.replace("#include <project_vertex>",`roofLine=roofElevation;facadeWorld=(modelMatrix*vec4(transformed,1.)).xyz;facadeNormal=normalize(mat3(modelMatrix)*normal);evidence=heightEvidence;facadeParams=facadeInfo;
#include <project_vertex>`),L.fragmentShader=`varying float roofLine;varying vec3 facadeWorld;varying vec3 facadeNormal;varying float evidence;varying vec3 facadeParams;uniform float regionDay,heightSourceMode;uniform vec3 directColor,levelsColor,unknownColor;
`+L.fragmentShader,L.fragmentShader=L.fragmentShader.replace("#include <color_fragment>",`#include <color_fragment>
    vec3 evidenceColor=evidence>1.5?directColor:evidence>.5?levelsColor:unknownColor;vec2 windowUV=vec2(abs(facadeNormal.x)>.6?facadeWorld.z:facadeWorld.x,(facadeWorld.y-facadeParams.x)/max(.7,facadeParams.y))*vec2(.32,1.);vec2 cell=fract(windowUV);float windows=step(.20,cell.x)*step(cell.x,.75)*step(.23,cell.y)*step(cell.y,.72)*(1.-step(.55,abs(facadeNormal.y)));float windowScale=1.-smoothstep(.7,2.5,max(length(dFdx(windowUV)),length(dFdy(windowUV))));float curtainWall=step(1.5,facadeParams.z)*(1.-step(.55,abs(facadeNormal.y)));
    windows*=windowScale*min(1.,facadeParams.z)*(1.-curtainWall)*(1.-smoothstep(700.,2400.,distance(cameraPosition,facadeWorld)));
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.105,.17,.19),windows*.64);
    float contact=1.-exp(-max(0.,facadeWorld.y-facadeParams.x)*1.3);
    diffuseColor.rgb*=mix(.65,1.,contact);
    float sill=step(.17,cell.y)*step(cell.y,.23)*step(.18,cell.x)*step(cell.x,.78)*facadeParams.z*(1.-step(.55,abs(facadeNormal.y)));
    diffuseColor.rgb*=1.-sill*.18;
    float wallFace=1.-smoothstep(.4,.8,abs(facadeNormal.y));
    float roofEdge=(1.-smoothstep(.14,.3,roofLine-facadeWorld.y))*step(facadeWorld.y,roofLine)*wallFace;
    diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*.64,roofEdge*.65);
    float roofWear=(sin(facadeWorld.x*.63)*sin(facadeWorld.z*.41)*.025+sin(facadeWorld.x*.08+facadeWorld.z*.11)*.035)*(1.-wallFace);
    diffuseColor.rgb*=1.+roofWear;
    float glassHeight=clamp((facadeWorld.y-facadeParams.x)/max(1.,roofLine-facadeParams.x),0.,1.);
    vec3 reflectedGlass=mix(vec3(.115,.23,.245),vec3(.31,.43,.43),glassHeight);
    float broadReflection=sin(facadeWorld.y*.043+facadeWorld.x*.002)*.035;
    float grazing=pow(1.-abs(dot(normalize(cameraPosition-facadeWorld),normalize(facadeNormal))),3.);
    reflectedGlass+=vec3(broadReflection)+vec3(.11,.12,.11)*grazing;
    vec2 curtainUV=vec2(abs(facadeNormal.x)>.6?facadeWorld.z:facadeWorld.x,(facadeWorld.y-facadeParams.x)/max(.7,facadeParams.y));
    vec2 curtainCell=fract(curtainUV*vec2(.6,1.));
    float floorAA=max(fwidth(curtainUV.y),.002),columnAA=max(fwidth(curtainUV.x*.6),.002);
    float floors=1.-smoothstep(.015-floorAA,.015+floorAA,min(curtainCell.y,1.-curtainCell.y));
    float columns=1.-smoothstep(.018-columnAA,.018+columnAA,min(curtainCell.x,1.-curtainCell.x));
    vec3 curtainColor=mix(reflectedGlass,vec3(.30,.35,.34),clamp(floors*.7+columns*.45,0.,1.));
    diffuseColor.rgb=mix(diffuseColor.rgb,curtainColor,curtainWall);
    diffuseColor.rgb=mix(diffuseColor.rgb,evidenceColor,heightSourceMode);`),L.fragmentShader=L.fragmentShader.replace("#include <roughnessmap_fragment>",`#include <roughnessmap_fragment>
roughnessFactor=mix(roughnessFactor,.24,curtainWall*(1.-heightSourceMode));`),L.fragmentShader=L.fragmentShader.replace("#include <metalnessmap_fragment>",`#include <metalnessmap_fragment>
metalnessFactor=mix(metalnessFactor,.18,curtainWall*(1.-heightSourceMode));`),L.fragmentShader=L.fragmentShader.replace("#include <emissivemap_fragment>",`#include <emissivemap_fragment>
    totalEmissiveRadiance+=vec3(.28,.24,.17)*curtainWall*(.10+.12*sin(floor(curtainUV.y)*1.73))*(1.-regionDay)*(1.-heightSourceMode);
    vec2 litCell=floor(vec2(abs(facadeNormal.x)>.6?facadeWorld.z:facadeWorld.x,(facadeWorld.y-facadeParams.x)/max(.7,facadeParams.y))*vec2(.32,1.));float lit=step(.55,fract(sin(dot(litCell,vec2(12.989,78.233)))*43758.5));totalEmissiveRadiance+=vec3(.85,.48,.17)*windows*lit*(1.-regionDay)*(1.-heightSourceMode);`)};const Ut=d(new Gt({color:16777215,roughness:1})),q=d(new Gt({color:7102544,roughness:1}));function H(L,$){mt(L);const B=new We;B.name="Region detail "+L,e.add(B);const w={positions:[],normals:[],colors:[],indices:[],evidence:[],facade:[],roofTop:[]},S=[];let z=0;const Z={height:0,levels:0,unknown:0};B.userData.facadeRanges=[];for(const gt of $.buildings||[]){const _t=w.facade.length/3,Dt=lg(w,gt,g);if(Dt){const Bt=w.facade[_t*3]+Dt.eaves;for(let St=_t;St<w.facade.length/3;St++)w.roofTop.push(Bt);B.userData.facadeRanges.push({entry:gt,start:_t,end:w.facade.length/3,use:Dt.windowUse}),z++,Z[Dt.source]++}}if(w.positions.length){const gt=new _e;gt.setAttribute("position",new $t(w.positions,3)),gt.setAttribute("normal",new $t(w.normals,3)),gt.setAttribute("color",new $t(w.colors,3)),gt.setAttribute("heightEvidence",new $t(w.evidence,1)),gt.setAttribute("facadeInfo",new $t(w.facade,3)),gt.setAttribute("roofElevation",new $t(w.roofTop,1)),B.userData.facadeAttribute=gt.getAttribute("facadeInfo"),gt.setIndex(w.indices),D(B,gt,vt,!0)}B.userData.heightSources=Z;for(const[gt,_t]of $.roads||[]){const Dt=Math.max(1.5,Number(_t)||4),Bt=[],St=[];let ht=0;for(let kt=2;kt<gt.length;kt+=2){const Ft=gt[kt-2],Xt=gt[kt-1],Y=gt[kt],Pt=gt[kt+1],Et=Math.hypot(Y-Ft,Pt-Xt);if(Et<.1)continue;const Ot=-(Pt-Xt)/Et*Dt/2,bt=(Y-Ft)/Et*Dt/2,ft=Math.max(1,Math.ceil(Et/45));for(let zt=0;zt<ft;zt++){const se=Ft+(Y-Ft)*zt/ft,ue=Xt+(Pt-Xt)*zt/ft,ce=Ft+(Y-Ft)*(zt+1)/ft,ae=Xt+(Pt-Xt)*(zt+1)/ft;for(const[qe,Se]of[[se+Ot,ue+bt],[se-Ot,ue-bt],[ce+Ot,ae+bt],[ce-Ot,ae-bt]])Bt.push(qe,g(qe,Se)+.3,Se);St.push(ht,ht+2,ht+1,ht+1,ht+2,ht+3),ht+=4}}if(!Bt.length)continue;const It=new _e;It.setAttribute("position",new $t(Bt,3)),It.setIndex(St),It.computeVertexNormals(),S.push(It)}k(B,S,W);const tt=j3($.roads,g);if(tt.attributes.position.count){const gt=D(B,tt,K);gt.name="illustrative-road-finish"}else tt.dispose();const ct=K3($,g,(gt,_t)=>T(gt,_t,s,x),Bc);if(ct.length){const gt=J3(ct,Ut,q);B.add(gt),gt.visible=f.value===0,B.userData.parkTrees=ct.length}return B.userData.buildingCount=z,B.userData.roadCount=($.roads||[]).length,at.add(L,$),J.add(L,$),B.userData.landscapeData=$,yt=!0,c.set(L,B),h.tiles=c.size,h.buildings+=z,h.tileRoads+=B.userData.roadCount,B}function mt(L){at.remove(L),J.remove(L);const $=c.get(L);$&&($.traverse(B=>{B.geometry?.dispose(),B.isInstancedMesh&&B.dispose()}),e.remove($),h.buildings-=$.userData.buildingCount,h.tileRoads-=$.userData.roadCount,c.delete(L),yt=!0,h.tiles=c.size)}function dt(){for(const L of[...c.keys()])mt(L);e.traverse(L=>L.geometry?.dispose());for(const L of l)L.dispose();lt.dispose(),R.dispose(),at.dispose(),J.dispose(),F?.texture.dispose(),v.dispose(),C.dispose(),i.remove(e)}const J=kh(e,g,{surfaceOffset:.34}),at=hg(e,g),Q=(L,$)=>T(L,$,s,x),lt=ig(e,g,Q),R=rg(e,Q);let yt=!1;return{root:e,stats:h,ground:g,addTile:H,removeTile:mt,dispose:dt,setLandscapeData(L){if(L?.raster){const $=W3(L.raster,t.stats?.originLonLat);F?.texture.dispose(),F=$,lt.setClassSampler($.classAt),b.worldCoverMap.value=$.texture,b.worldCoverOrigin.value.copy($.origin),b.worldCoverSize.value.copy($.size)}lt.setData(L),R.setData(L)},setHeightSourceVisible(L){lt.setEvidence(L),R.setEvidence(L),f.value=L?1:0,at.setEvidence(L);for(const $ of c.values()){const B=$.getObjectByName("mapped-park-canopies");B&&(B.visible=!L)}},setVisible(L){e.visible=L},update(L,$,B=1,w){J.update(L,$,w,B),yt&&(yt=!1,lt.setObstacles([...c.values()].flatMap(Z=>Z.userData.landscapeData?.buildings||[]),[...c.values()].flatMap(Z=>Z.userData.landscapeData?.roads||[]))),lt.update(w,B),R.update(L,$,B,w);const S=w?w.position.y-g(w.position.x,w.position.z):1/0;if(w)for(const Z of c.values()){const tt=Z.getObjectByName("mapped-park-canopies");if(!tt)continue;const ct=tt.userData.canopyBounds,gt=w.position.distanceTo(ct.center)-ct.radius<1e3&&S<850;tt.children[0].visible=gt,tt.children[1].visible=!gt}if(at.update(w,B))for(const Z of c.values()){const tt=Z.userData.facadeAttribute;if(!tt)continue;let ct=!1;for(const gt of Z.userData.facadeRanges){const _t=at.has(gt.entry)?0:gt.use;if(tt.getZ(gt.start)!==_t){ct=!0;for(let Dt=gt.start;Dt<gt.end;Dt++)tt.setZ(Dt,_t)}}ct&&(tt.needsUpdate=!0)}u.time.value=$,u.day.value=B,Yt.opacity=(1-B)*.65;const z=i.children.find(Z=>Z.isDirectionalLight);z&&u.sun.value.copy(z.position).sub(z.target.position).normalize(),w&&(j.opacity=ve.lerp(.16,.48,ve.smoothstep(w.position.y,500,12e3)))}}}const Xh=!0,pg=!1;async function mg(){return qo(zi("region/overview.json","./"),zi("region/overview.jcp.gz","./"))}async function gg(i){return qo(zi(i.url,"./"),zi(i.url.replace(/\.json$/,".jcp.gz"),"./"))}async function xg(){return qo(zi("region/landcover.json","./"),zi("region/landcover.jcp.gz","./"))}class _g{constructor({load:t,add:e,remove:n,concurrency:s=2,cacheLimit:r=16,onStatus:o=()=>{}}){Object.assign(this,{load:t,add:e,remove:n,concurrency:s,cacheLimit:r,onStatus:o}),this.cache=new Map,this.pending=new Map,this.active=new Set,this.wanted=new Map,this.failed=new Set,this.disposed=!1}setWanted(t){if(!this.disposed){this.wanted=new Map(t.map(e=>[e.id,e]));for(const e of this.active)this.wanted.has(e)||(this.remove(e),this.active.delete(e));for(const e of this.failed)this.wanted.has(e)||this.failed.delete(e);for(const[e]of this.wanted)if(this.cache.has(e)&&!this.active.has(e)){const n=this.cache.get(e);this.cache.delete(e),this.cache.set(e,n),this.add(e,n),this.active.add(e)}this.trim(),this.pump()}}trim(){for(const t of this.cache.keys()){if(this.cache.size<=this.cacheLimit)break;this.active.has(t)||this.cache.delete(t)}}pump(){if(!this.disposed){for(const[t,e]of this.wanted){if(this.pending.size>=this.concurrency)break;if(this.cache.has(t)||this.pending.has(t)||this.failed.has(t))continue;const n=Promise.resolve().then(()=>this.load(e));this.pending.set(t,n),n.then(s=>{this.disposed||!s||(this.cache.set(t,s),this.wanted.has(t)&&!this.active.has(t)&&(this.add(t,s),this.active.add(t)),this.trim())}).catch(()=>{this.disposed||this.failed.add(t)}).finally(()=>{this.pending.delete(t),this.pump(),this.onStatus({pending:this.pending.size,failed:this.failed.size,active:this.active.size})})}this.onStatus({pending:this.pending.size,failed:this.failed.size,active:this.active.size})}}dispose(){this.disposed=!0;for(const t of this.active)this.remove(t);this.active.clear(),this.cache.clear(),this.wanted.clear()}}function qh(i,t,e,n=9){if(e>14e3)return[];const s=Math.max(1800,Math.min(5e3,e*1.35));return i.map(r=>{const[o,a,l,c]=r.bounds,h=Math.max(o-t[0],0,t[0]-l),f=Math.max(a-t[1],0,t[1]-c);return{tile:r,distance:Math.hypot(h,f),center:Math.hypot((o+l)/2-t[0],(a+c)/2-t[1])}}).filter(r=>r.distance<s).sort((r,o)=>r.distance-o.distance||r.center-o.center).slice(0,n).map(r=>r.tile)}function Kn(i){const t=[1/0,1/0,-1/0,-1/0];for(const e of i)for(let n=0;n<e.length;n+=2)t[0]=Math.min(t[0],e[n]),t[1]=Math.min(t[1],e[n+1]),t[2]=Math.max(t[2],e[n]),t[3]=Math.max(t[3],e[n+1]);if(!t.every(Number.isFinite))throw new Error("No valid region boundary");return t}function Is(i,t,e,n=0){const[s,r,o,a]=i,l=(s+o)/2,c=(r+a)/2,f=Math.max((o-s)/Math.max(.3,t),a-r,1e3)/(2*Math.tan(e*Math.PI/360))*1.1;return{position:[l,n+f,c+f*.95],target:[l,n,c]}}function Yh(i,t=0,e=1){const[n,s]=i.center,r=Math.max(i.bounds[2]-i.bounds[0],i.bounds[3]-i.bounds[1]),o=Math.max(350,Math.min(950,r*.2))/Math.sqrt(Math.max(.6,Math.min(1,e)));return{position:[n+o*.55,t+o,s+o*1.7],target:[n,t,s]}}function jh(i,t=0,e=1){const[n,s]=i.center,[r,o,a,l]=i.bounds,c=Math.max((a-r)/Math.max(.5,e),l-o),h=Math.max(650,Math.min(4500,c*.95));return{position:[n+h*.13,t+h,s+h*.55],target:[n,t,s]}}function Zh(i){const t=Math.max(0,Number(i.buildingCount)||0);return{title:i.name,count:`기본 자료의 건물 윤곽 ${t.toLocaleString("ko-KR")}개`,sources:Number.isFinite(i.osmBuildingCount)&&Number.isFinite(i.eastAsianBuildingCount)?`OSM ${i.osmBuildingCount.toLocaleString("ko-KR")}개 · 자동 추출 보완 ${i.eastAsianBuildingCount.toLocaleString("ko-KR")}개`:"",note:t===0?"이 지도 자료에는 건물이 기록되어 있지 않습니다. 사람이 살지 않는다는 뜻은 아닙니다.":"건물 수에는 지도에 기록된 윤곽과 자동 추출한 보완 윤곽이 포함될 수 있습니다. 위치·높이·외관은 실제와 다를 수 있습니다."}}function al(i){return[...i.boundary,...(i.islands||[]).flatMap(t=>t.boundary||[])]}function vg(i,t,e=2e3){const[n,s]=t,r=Math.floor(n/e),o=Math.floor(s/e),a=i.find(l=>l.bounds[0]<=n&&l.bounds[2]>n&&l.bounds[1]<=s&&l.bounds[3]>s);return a?{tile:a,placeholder:!1}:{tile:{id:`live:${r}_${o}`,bounds:[r*e,o*e,(r+1)*e,(o+1)*e]},placeholder:!0}}class Mg{constructor({load:t,apply:e,restore:n,onStatus:s=()=>{},settleMs:r=900}){Object.assign(this,{load:t,apply:e,restore:n,onStatus:s,settleMs:r}),this.enabled=!1,this.generation=0,this.pending=null,this.rendered=null,this.anchor=null,this.key=null,this.failedKey=null,this.stableSince=0}emit(t){const e=JSON.stringify(t);this.statusKey!==e&&(this.statusKey=e,this.onStatus(t))}setEnabled(t){this.enabled=!!t,this.cancel()}cancel(t="waiting"){this.generation++,this.pending?.controller.abort(),this.pending=null,this.rendered&&(this.restore(this.rendered),this.rendered=null),this.anchor=null,this.key=null,this.failedKey=null,this.emit({state:this.enabled?t:"off"})}pause(){this.generation++,this.pending?.controller.abort(),this.pending=null,this.anchor=null,this.key=this.rendered?.id||null,this.failedKey=null,this.rendered||this.emit({state:this.enabled?"waiting":"off"})}update({tile:t,localData:e,placeholder:n=!1,pose:s,eligible:r,moving:o=!1,now:a}){if(!this.enabled)return;if(!r||!t||!e){this.pending||this.rendered||this.key?this.cancel("unavailable"):this.emit({state:"unavailable"});return}if(this.rendered?.id===t.id)return;if(this.rendered&&this.cancel(),o){this.pause();return}if((this.anchor&&s.some((u,d)=>Math.abs(u-this.anchor[d])>.75)||!this.anchor||this.key!==t.id)&&(this.cancel(),this.key=t.id,this.anchor=[...s],this.stableSince=a),this.pending||this.rendered||this.failedKey===t.id||a-this.stableSince<this.settleMs)return;const c=++this.generation,h=new AbortController,f={controller:h,generation:c};this.pending=f,this.emit({state:"loading",id:t.id,localCount:e.buildings?.length||0}),Promise.resolve().then(()=>{if(h.signal.aborted)throw new Error("Cancelled");return this.load(t,e,h.signal)}).then(u=>{!this.enabled||c!==this.generation||h.signal.aborted||(this.apply(t.id,u),this.rendered={id:t.id,localData:e,placeholder:n},this.emit({state:"active",id:t.id,count:u.buildings?.length||0,localCount:e.buildings?.length||0}))}).catch(()=>{c===this.generation&&(this.restore({id:t.id,localData:e,placeholder:n}),this.failedKey=t.id,this.emit({state:"error",id:t.id,localCount:e.buildings?.length||0}))}).finally(()=>{this.pending===f&&(this.pending=null)})}dispose(){this.setEnabled(!1)}}const kc="https://portal.esrikr.com/arcgis/rest/services/MOIS_KR_Buildings_v2/FeatureServer/0",I0=126.526,U0=33.518,N0=92800,F0=110900,Vc=250,yg=3,Sg=25e3,bg=45e3,wg="(sig_cd='50110' OR sig_cd='50130')";function Kh(){return new DOMException("Online building request canceled","AbortError")}function Es(i){if(i?.aborted)throw Kh()}function Ue(i){throw new Error("Online buildings: "+i)}function Eg(i){return i?.exceededTransferLimit===!0||i?.properties?.exceededTransferLimit===!0}function ll(i,t,e){let n=!1;for(let s=0,r=e.length-2;s<e.length;r=s,s+=2){const o=e[s],a=e[s+1],l=e[r],c=e[r+1];a>t!=c>t&&i<(l-o)*(t-a)/(c-a)+o&&(n=!n)}return n}function Jh(i){return(i.islands||[]).filter(t=>{const e=t.bounds;return e&&!(t.areaM2>1e8||(e[2]-e[0])*(e[3]-e[1])>2e8)})}function Tg(i,t,e){return Jh(e).some(n=>{const s=n.bounds;return i>=s[0]&&i<=s[2]&&t>=s[1]&&t<=s[3]&&(n.boundary||[]).some(r=>ll(i,t,r))})}function Ag(i,t,e,n,s){let r=0,o=1;const a=e-i,l=n-t;for(const[c,h]of[[-a,i-s[0]],[a,s[2]-i],[-l,t-s[1]],[l,s[3]-t]]){if(c===0){if(h<0)return!1;continue}const f=h/c;if(c<0?r=Math.max(r,f):o=Math.min(o,f),r>o)return!1}return!0}function Cg(i,t){return[...t.boundary||[],...Jh(t).flatMap(n=>n.boundary||[])].some(n=>{for(const[s,r]of[[i[0],i[1]],[i[2],i[1]],[i[2],i[3]],[i[0],i[3]]])if(ll(s,r,n))return!0;for(let s=0;s<n.length;s+=2){const r=(s+2)%n.length;if(Ag(n[s],n[s+1],n[r],n[r+1],i))return!0}return!1})}function Rg(i){(!Array.isArray(i)||i.length<2||!Number.isFinite(i[0])||!Number.isFinite(i[1]))&&Ue("invalid footprint coordinate");const[t,e]=i;return(t<124||t>129||e<31||e>35)&&Ue("unexpected coordinate reference system"),[(t-I0)*N0,(U0-e)*F0]}function Gc(i){(!Array.isArray(i)||i.length<4)&&Ue("missing footprint ring");const t=[];for(const e of i)t.push(...Rg(e));return t.length>=4&&Math.abs(t[0]-t.at(-2))<.001&&Math.abs(t[1]-t.at(-1))<.001&&t.splice(-2),t.length<6&&Ue("degenerate footprint ring"),t}function Pg(i,t,e){const n=i.properties;(!n||!Object.hasOwn(n,"sig_cd")||!Object.hasOwn(n,"gro_flo_co"))&&Ue("missing building attributes");const s=i.geometry;(!s||!["Polygon","MultiPolygon"].includes(s.type))&&Ue("missing polygon geometry");const r=s.type==="Polygon"?[s.coordinates]:s.coordinates;(!Array.isArray(r)||!r.length)&&Ue("empty polygon geometry");const o=r.map(x=>((!Array.isArray(x)||!x.length)&&Ue("empty polygon part"),{ring:Gc(x[0]),holes:x.slice(1).map(Gc)})),a=[1/0,1/0,-1/0,-1/0];for(const{ring:x}of o)for(let p=0;p<x.length;p+=2)a[0]=Math.min(a[0],x[p]),a[1]=Math.min(a[1],x[p+1]),a[2]=Math.max(a[2],x[p]),a[3]=Math.max(a[3],x[p+1]);let l=(a[0]+a[2])/2,c=(a[1]+a[3])/2;const h=t.bounds;for(const x of[h[0],h[2]])Math.abs(l-x)<1e-5&&(l=x);for(const x of[h[1],h[3]])Math.abs(c-x)<1e-5&&(c=x);if(l<h[0]||l>=h[2]||c<h[1]||c>=h[3])return[];const f=String(n.sig_cd);if(!["50110","50130"].includes(f)||!((e.boundary||[]).some(x=>ll(l,c,x))||Tg(l,c,e)))return[];const u=Number(n.gro_flo_co),d=Number.isInteger(u)&&u>0&&u<=200?u:0,g=String(n.objectid??i.id);return o.map(({ring:x,holes:p},m)=>[x,d*3,"yes",d?"levels":"unknown",{geometrySource:"moisLive",sourceId:g,sourcePart:m,...d?{"building:levels":d}:{},...p.length?{holes:p}:{}}])}async function Dg(i,t,e,n){globalThis.location?.protocol&&!["http:","https:"].includes(globalThis.location.protocol)&&Ue("available only on the HTTP(S) app");const s=i?.bounds;(!Array.isArray(s)||s.length!==4||!s.every(Number.isFinite)||s[0]>=s[2]||s[1]>=s[3])&&Ue("invalid tile bounds"),(s[2]-s[0]>2000.01||s[3]-s[1]>2000.01)&&Ue("request exceeds one 2 km tile"),Es(n),Cg(s,e)||Ue("tile is outside mapped Jeju province and offshore islands");const r=new AbortController,o=()=>r.abort();n?.addEventListener("abort",o,{once:!0});let a=!1;const l=setTimeout(()=>{a=!0,r.abort()},bg),c=I0+s[0]/N0,h=I0+s[2]/N0,f=U0-s[3]/F0,u=U0-s[1]/F0,d={where:wg,geometry:[c,f,h,u].join(","),geometryType:"esriGeometryEnvelope",inSR:"4326",outSR:"4326",spatialRel:"esriSpatialRelIntersects"};async function g(x){Es(r.signal);const p=new URL(kc+"/query");p.search=new URLSearchParams({...d,...x}).toString();const m=await fetch(p,{credentials:"omit",referrerPolicy:"no-referrer",cache:"no-store",signal:r.signal});m.ok||Ue("HTTP "+m.status);const _=await m.json();return Es(r.signal),_?.error&&Ue("service rejected the query"),Eg(_)&&Ue("service returned truncated results"),_}try{const x=await g({returnIdsOnly:"true",returnGeometry:"false",f:"json"});Array.isArray(x.objectIds)||Ue("missing object ID list"),x.objectIds.length>Sg&&Ue("tile too dense; retain local footprints");const p=x.objectIds.map(C=>((!Number.isSafeInteger(C)||C<0)&&Ue("invalid object ID"),C)).sort((C,v)=>C-v);new Set(p).size!==p.length&&Ue("duplicate object IDs");const m=[];for(let C=0;C<p.length;C+=Vc)m.push(p.slice(C,C+Vc));const _=new Array(m.length);let M=0;async function y(){for(;M<m.length;){Es(r.signal);const C=M++,v=m[C],b=await g({objectIds:v.join(","),outFields:"objectid,sig_cd,gro_flo_co",returnGeometry:"true",orderByFields:"objectid ASC",f:"geojson"});(b?.type!=="FeatureCollection"||!Array.isArray(b.features))&&Ue("missing feature collection"),b.features.length!==v.length&&Ue("incomplete feature batch");const F=new Set(v.map(String));for(const P of b.features){const D=String(P.properties?.objectid??P.id);F.delete(D)||Ue("unexpected or duplicate feature ID")}F.size&&Ue("missing feature IDs"),_[C]=b.features}}const T=Array.from({length:Math.min(yg,m.length)},()=>y());try{await Promise.all(T)}catch(C){throw r.abort(),await Promise.allSettled(T),C}Es(n),Es(r.signal);const A=[];for(const C of _)for(const v of C)A.push(...Pg(v,i,e));return{...t,roads:t?.roads||[],parks:t?.parks||[],buildings:A,liveSource:{id:"moisKrBuildingsV2",name:"MOIS KR Buildings v2",url:kc,onlineOnly:!0,objectCount:p.length,buildingCount:A.length}}}catch(x){throw n?.aborted?Kh():(a&&Ue("request timed out"),x)}finally{clearTimeout(l),n?.removeEventListener("abort",o),r.abort()}}const Lg=new Set(["w550343242","w766674615","w200720586","w242454273"]);function Ig(i){return(i.features||[]).filter(t=>Lg.has(t.sourceOSM)&&t.name&&t.rings?.[0]?.length>=6).map(t=>{const e=[1/0,1/0,-1/0,-1/0],n=t.rings[0];for(let s=0;s<n.length;s+=2)e[0]=Math.min(e[0],n[s]),e[1]=Math.min(e[1],n[s+1]),e[2]=Math.max(e[2],n[s]),e[3]=Math.max(e[3],n[s+1]);return{id:t.sourceOSM,name:t.name,kind:t.kind,bounds:e,center:[(e[0]+e[2])/2,(e[1]+e[3])/2],boundary:t.rings,source:t.sourceOSM}})}const Ug={id:"w1577671881-w1577671882",name:"제주 드림타워",kind:"tower",center:[-4122.45,3621.25],bounds:[-4174,3551.5,-4070.9,3691],boundary:[],source:"w1577671881/w1577671882"};function $h(i,t=0,e=1){const[n,s]=i.center,r=e<.8,o=Math.max(i.bounds[2]-i.bounds[0],i.bounds[3]-i.bounds[1]);if(i.kind==="tower")return{position:[n+480,t+135,s+140],target:[n,t+80,s]};if(i.kind==="aerodrome")return{position:[n+(r?-3300:450),t+(r?1250:950),s-(r?2300:3e3)],target:[n,t+15,s]};const a=i.id==="w242454273"?1:-1,l=i.kind==="harbour"?o*(r?1.6:.9):Math.max(r?550:380,o*(r?1.65:1));return{position:[n-l*.17,t+l*.28,s+a*l],target:[n,t+8,s-a*o*.12]}}const Ua=i=>i.normalize("NFKC").toLowerCase().replace(/[()·\s-]/g,"");function dr(i,t){const e=Ua(t);if(!e)return!0;const n=[Ua(i)],s=i.match(/^(.+?)\s*\((.+)\)$/);return s&&n.push(Ua(s[2]+s[1])),n.some(r=>r.includes(e))}function Ng(i,t,e,n="regions",s=!1){const r={regions:i.filter(l=>dr(l.name,e)||dr(`${l.city||""} ${l.name}`,e)||!!(l.city&&dr(`${l.city.replace(/시$/,"")} ${l.name}`,e))),islands:t.filter(l=>dr(l.name,e))},o=n==="regions"?"islands":"regions",a=s&&r[n].length===0&&r[o].length>0?o:n;return{...r,tab:a}}const _n=new df,ke=new h3({antialias:!0,logarithmicDepthBuffer:!0,powerPreference:"high-performance"});ke.setPixelRatio(Math.min(devicePixelRatio,1.8));ke.setSize(innerWidth,innerHeight);ke.outputColorSpace=hn;ke.toneMapping=k0;ke.toneMappingExposure=1.05;ke.shadowMap.enabled=!0;ke.shadowMap.autoUpdate=!1;ke.shadowMap.needsUpdate=!0;ke.shadowMap.type=pr;document.querySelector("#view").append(ke.domElement);const Qh=()=>innerWidth<=600?57:48,Jt=new Rn(Qh(),innerWidth/innerHeight,.15,6e5),Qt=new f3(Jt,ke.domElement);Qt.enableDamping=!0;Qt.dampingFactor=.065;Qt.screenSpacePanning=!1;Qt.zoomToCursor=!0;Qt.minDistance=4;Qt.maxDistance=35e4;Qt.maxPolarAngle=Math.PI*.495;Qt.mouseButtons={LEFT:gi.PAN,MIDDLE:gi.DOLLY,RIGHT:gi.ROTATE};Qt.touches={ONE:Li.PAN,TWO:Li.DOLLY_PAN};Qt.rotateSpeed=.5;Qt.panSpeed=.8;const Pr=new Map;let vr=null;const cl=()=>{const[i,t]=[...Pr.values()];return i&&t?Math.atan2(t.y-i.y,t.x-i.x):null};ke.domElement.addEventListener("pointerdown",i=>{i.pointerType==="touch"&&(Pr.set(i.pointerId,{x:i.clientX,y:i.clientY}),vr=cl())});ke.domElement.addEventListener("pointermove",i=>{if(!Pr.has(i.pointerId))return;Pr.set(i.pointerId,{x:i.clientX,y:i.clientY});const t=cl();if(t!==null&&vr!==null){let e=t-vr;if(e=Math.atan2(Math.sin(e),Math.cos(e)),Math.abs(e)<.4){const n=Jt.position.clone().sub(Qt.target);n.applyAxisAngle(new O(0,1,0),-e),Jt.position.copy(Qt.target).add(n),Qt.update()}}vr=t});for(const i of["pointerup","pointercancel","lostpointercapture"])ke.domElement.addEventListener(i,t=>{Pr.delete(t.pointerId),vr=cl()});const O0=new c1(13165040,8224869,1.45);_n.add(O0);const Ln=new d1(16769715,3.7);Ln.castShadow=!0;Ln.shadow.mapSize.set(2048,2048);Ln.shadow.bias=-15e-5;Ln.shadow.normalBias=.1;Ln.shadow.camera.near=10;Ln.shadow.camera.far=8500;_n.add(Ln,Ln.target);_n.fog=new J0(11717074,32e-5);const Fg=O3(_n);ke.domElement.tabIndex=0;ke.domElement.setAttribute("aria-label","드래그로 이동하고 휠로 확대하는 제주시 지도");let Ce,Ie,$i,rr,xn=!0,Dr=!1,Zi=null,Fo="overview",Lr=0,Na=0,Fa=0;const bo=[];let Oo=[],Ni,hl=!1;const wo=/^https?:$/.test(location.protocol),Mr=new We;_n.add(Mr);const Og=new Vs({color:"#f4be70",transparent:!0,opacity:.8,depthTest:!1});let Hc=performance.now(),As,Rs,Ji,Le=null,Jn=!1,Eo=0,yr=0,or=0,Us="day",dn=1,di=0;const He={overview:{label:"제주 전체",position:[0,65e3,25e3],target:[0,0,9e3]},aerial:{label:"항공",position:[-270,210,850],target:[225,10,100]},port:{label:"제주항",position:[1400,55,-665],target:[1550,13,-755]},tapdong:{label:"탑동",position:[540,230,-400],target:[-350,5,260]},sanjicheon:{label:"산지천",position:[238,40,390],target:[325,8,232]},street:{label:"골목",position:[0,14,0],target:[0,10,0]}};function zg(){const i=Jt.position.clone(),t=Qt.target.clone(),e=Jt.quaternion.clone(),n=Jt.zoom,s=Qt.enableDamping,r=Qt.autoRotate;Qt.enableDamping=!1,Qt.autoRotate=!1,Qt.update(),Jt.position.copy(i),Qt.target.copy(t),Jt.zoom=n,Jt.updateProjectionMatrix(),Qt.update(),Jt.position.copy(i),Qt.target.copy(t),Jt.quaternion.copy(e),Qt.enableDamping=s,Qt.autoRotate=r}function Bg(i,t=!1){const e=He[i];if(!e)return;zg();const n=new O(...e.position),s=new O(...e.target);t||matchMedia("(prefers-reduced-motion: reduce)").matches?(Jt.position.copy(n),Qt.target.copy(s),Qt.update(),Le=null):Le={from:Jt.position.clone(),targetFrom:Qt.target.clone(),to:n,targetTo:s,elapsed:0,duration:Jn?5:ve.clamp(Jt.position.distanceTo(n)/1600+1.8,1.8,2.5)},document.querySelectorAll("[data-place]").forEach(r=>{r.classList.toggle("active",r.dataset.place===i),r.setAttribute("aria-current",r.dataset.place===i?"true":"false")})}function z0(i){xn=i,Ni?.cancel(i?"waiting":"unavailable"),Mr.visible=i,document.querySelector("#height-evidence").disabled=!i,document.querySelector("#height-mode-note").hidden=i,i||(document.querySelector("#place-card").hidden=!0),document.querySelector("#map-status").textContent="",Ie?.setVisible?.(i),Ie?.root&&(Ie.root.visible=i),Zi&&(Zi.visible=!i),document.querySelector("#map-labels").hidden=!i,document.querySelector("#island-inset").hidden=!i,i||$i?.setWanted([])}async function kg(){return rr||(rr=(async()=>{document.querySelector("#map-status").textContent="원도심을 불러오고 있습니다",As=await V3();const i=new Set(_n.children);Rs=U3(_n,As),Ji=N3(_n,As,Rs.ground),Zi=new We,Zi.name="Detailed original downtown";const t=_n.children.filter(s=>!i.has(s));_n.add(Zi);for(const s of t)Zi.attach(s);const e=Ji.street??As.spots.market,n=Ji.target??[e[0],e[1]-80];return He.street.position=[e[0],Rs.ground(...e)+2.8,e[1]],He.street.target=[n[0],Rs.ground(...n)+3.3,n[1]],Ji.setInfillVisible?.(document.querySelector("#infill").checked),Zi.visible=!xn,document.querySelector("#map-status").textContent="",As})().catch(i=>{throw rr=null,document.querySelector("#map-status").textContent="원도심을 불러오지 못했습니다. 다시 선택해 주세요.",i}),rr)}async function Pn(i,t=!1){if(!He[i])return;const e=++Lr,n=xn;if(i!=="overview"&&i!=="all-islands"&&!i.startsWith("region:")&&!i.startsWith("island:")&&!i.startsWith("city:")&&!i.startsWith("landmark:")){try{await kg()}catch(l){console.error(l);return}if(e!==Lr)return;z0(!1)}else z0(!0);Fo=i;for(const l of[...Mr.children])l.geometry.dispose(),Mr.remove(l);const s=Ce?.islands?.find(l=>i==="island:"+l.id),r=s||Ce?.settlements.find(l=>i==="region:"+l.id)||Oo.find(l=>i==="landmark:"+l.id);if(document.querySelector("#place-card").hidden=!s,s){const l=Zh(s);document.querySelector("#place-card-title").textContent=l.title,document.querySelector("#place-card-count").textContent=l.count,document.querySelector("#place-card-note").textContent=l.note,document.querySelector("#place-card-sources").textContent=l.sources,document.querySelector("#place-card-sources").hidden=!l.sources}if(r){for(const l of r.boundary){const c=[];for(let f=0;f<l.length;f+=2)c.push(l[f],Ie.ground(l[f],l[f+1])+10,l[f+1]);const h=new _e;h.setAttribute("position",new $t(c,3)),Mr.add(new bf(h,Og))}$i?.setWanted(qh(Ce.tiles,r.center,4e3))}const o=n!==xn;o&&(document.querySelector("#view").classList.add("mode-changing"),setTimeout(()=>document.querySelector("#view").classList.remove("mode-changing"),160)),Bg(i,t||o),document.querySelectorAll("[data-settlement]").forEach(l=>l.setAttribute("aria-current",String(i==="region:"+l.dataset.settlement))),document.querySelectorAll("[data-island]").forEach(l=>l.setAttribute("aria-current",String(i==="island:"+l.dataset.island)));const a=He[i]?.label??"제주 전체";document.querySelector("#current-place").textContent=a,document.querySelector("#region-picker").open=!1}function ul(i){["day","sunset","night"].includes(i)&&(Us=i,document.querySelectorAll("[data-time]").forEach(t=>{t.classList.toggle("active",t.dataset.time===Us),t.setAttribute("aria-pressed",String(t.dataset.time===Us))}))}function Sn(i){i||(Le=null),Jn=i,Eo=0;const t=document.querySelector("#tour");t.setAttribute("aria-pressed",String(Jn)),t.setAttribute("aria-label",Jn?"자동 둘러보기 멈춤":"자동 둘러보기 시작"),t.innerHTML=Jn?'<svg viewBox="0 0 24 24"><path d="M8 5v14M16 5v14"/></svg>':'<svg viewBox="0 0 24 24"><path d="m8 5 11 7-11 7Z"/></svg>',Jn&&(yr=0,Pn(Object.keys(He)[yr]))}for(const[i,t]of Object.entries(He)){const e=document.createElement("button");e.textContent=t.label,e.dataset.place=i,e.onclick=()=>{Sn(!1),Pn(i)},document.querySelector("#places").append(e)}document.querySelectorAll("[data-time]").forEach(i=>i.onclick=()=>ul(i.dataset.time));document.querySelector("#tour").onclick=()=>Sn(!Jn);document.querySelector("#info").onclick=()=>{const i=document.querySelector("#about");i.hidden=!i.hidden,document.querySelector("#info").setAttribute("aria-expanded",String(!i.hidden))};Qt.addEventListener("start",()=>{hl=!0,Ni?.pause(),Lr++,Le=null,Sn(!1)});Qt.addEventListener("end",()=>{hl=!1});ul("day");Pn("overview",!0);addEventListener("resize",()=>{if(Jt.aspect=innerWidth/innerHeight,Jt.fov=Qh(),Jt.updateProjectionMatrix(),ke.setSize(innerWidth,innerHeight),ke.setPixelRatio(Math.min(devicePixelRatio,1.8)),Dr){const i=Ce.boundary.filter(t=>Kn([t])[3]>-11e3);Object.assign(He.overview,Is(Kn(i.length?i:Ce.boundary),Jt.aspect,Jt.fov,150));for(const t of[...new Set(Ce.settlements.map(e=>e.city||"제주시"))]){const e=Ce.settlements.filter(n=>(n.city||"제주시")===t).flatMap(n=>n.boundary||[]).filter(n=>Kn([n])[3]>-11e3);e.length&&Object.assign(He["city:"+t],Is(Kn(e),Jt.aspect,Jt.fov,100))}for(const t of Ce.settlements)Object.assign(He["region:"+t.id],Yh(t,Ie.ground(...t.center),Jt.aspect));for(const t of Oo)Object.assign(He["landmark:"+t.id],$h(t,Ie.ground(...t.center),Jt.aspect));for(const t of Ce.islands||[])Object.assign(He["island:"+t.id],jh(t,Ie.ground(...t.center),Jt.aspect));Object.assign(He["all-islands"],Is(Kn(al(Ce)),Jt.aspect,Jt.fov,0))}});let Cs="regions";function zo(i=!1){const t=document.querySelector("#region-search").value,e=Ng(Ce?.settlements||[],Ce?.islands||[],t,Cs,i);Cs=e.tab;for(const o of["regions","islands"]){const a=document.querySelector(o==="regions"?"#region-list":"#island-list"),l=new Set(e[o].map(c=>String(c.id)));a.querySelectorAll("button[data-settlement],button[data-island]").forEach(c=>c.hidden=!l.has(c.dataset.settlement||c.dataset.island)),a.querySelectorAll("[data-city-group]").forEach(c=>c.hidden=![...c.querySelectorAll("button[data-settlement]")].some(h=>!h.hidden)),a.hidden=Cs!==o,document.querySelector(o==="regions"?"#region-count":"#island-count").textContent=String(e[o].length)}document.querySelectorAll("[data-picker]").forEach(o=>{const a=o.dataset.picker===Cs;o.setAttribute("aria-selected",String(a)),o.tabIndex=a?0:-1});const n=document.querySelector("#picker-empty");let s=0;document.querySelectorAll("#landmark-places button").forEach(o=>{o.hidden=!dr(o.textContent,t),o.hidden||s++}),n.hidden=e[Cs].length>0||s>0;const r=e.regions.length+e.islands.length>0;n.textContent=r?"이 탭에는 찾는 이름이 없습니다. 다른 탭도 확인해 주세요.":"찾는 이름이 없습니다. 다른 이름으로 검색해 주세요."}function Wc(i){Cs=i,zo()}document.querySelectorAll("[data-picker]").forEach(i=>{i.onclick=()=>Wc(i.dataset.picker),i.onkeydown=t=>{if(t.key==="ArrowLeft"||t.key==="ArrowRight"){t.preventDefault();const e=i.dataset.picker==="regions"?"islands":"regions";Wc(e),document.querySelector(`[data-picker="${e}"]`).focus()}}});document.querySelector("#region-search").oninput=()=>zo(!0);document.querySelectorAll("[data-map]").forEach(i=>i.onclick=()=>{Lr++,Le=null,Sn(!1);const t=Jt.position.clone().sub(Qt.target);i.dataset.map==="in"&&t.multiplyScalar(.68),i.dataset.map==="out"&&t.multiplyScalar(1.45),i.dataset.map==="rotate"&&t.applyAxisAngle(new O(0,1,0),Math.PI/6),i.dataset.map==="north"&&t.set(0,Math.max(t.y,t.length()*.55),Math.hypot(t.x,t.z)),Jt.position.copy(Qt.target).add(t),Qt.update()});function Xc(i){const t=document.querySelector("#online-state"),e=document.querySelector("#online-status"),n=r=>Number(r||0).toLocaleString("ko-KR");t.textContent=i.state==="active"?`중앙 ${n(i.count)}개`:i.state==="off"?"꺼짐":i.state==="error"?"연결 실패":i.state==="loading"?"불러오는 중":"대기";const s={off:"기본 건물 자료를 표시합니다.",waiting:"이동을 멈추면 중앙 2km × 2km 건물을 불러옵니다.",unavailable:"지역 지도에서 가까이 확대하고 이동을 멈추면 사용할 수 있습니다.",loading:"중앙 2km × 2km 온라인 건물을 불러오고 있습니다. 주변은 기본 자료입니다.",active:`중앙 2km × 2km: 온라인 건물 윤곽 ${n(i.count)}개 (기본 ${n(i.localCount)}개). 주변은 기본 자료입니다.`,error:`온라인 건물을 불러오지 못해 기본 자료 ${n(i.localCount)}개를 표시합니다.`};e.textContent=s[i.state]||s.off}document.querySelector("#online-panel").addEventListener("toggle",i=>{i.target.open&&(document.querySelector("#region-picker").open=!1)});document.querySelector("#region-picker").addEventListener("toggle",i=>{i.target.open&&(document.querySelector("#online-panel").open=!1)});async function Vg(){try{Ce=await mg(),Ie=dg(_n,Ce);const i=Ce.boundary.filter(l=>Kn([l])[3]>-11e3),t=Kn(al(Ce)),e=Kn(i.length?i:Ce.boundary);Object.assign(He.overview,Is(e,Jt.aspect,Jt.fov,150)),He["all-islands"]={label:"제주도 섬 전체",...Is(t,Jt.aspect,Jt.fov,0)};const n=document.querySelector("#region-list"),s=new Map;for(const l of[...new Set(Ce.settlements.map(c=>c.city||"제주시"))]){const h=Ce.settlements.filter(g=>(g.city||"제주시")===l).flatMap(g=>g.boundary||[]).filter(g=>Kn([g])[3]>-11e3);h.length&&(He["city:"+l]={label:l,...Is(Kn(h),Jt.aspect,Jt.fov,100)});const f=document.createElement("section");f.dataset.cityGroup=l,f.className="city-group";const u=document.createElement("button");u.className="city-heading",u.textContent=l,u.onclick=()=>{Sn(!1),Pn("city:"+l)};const d=document.createElement("div");d.className="city-destinations",f.append(u,d),n.append(f),s.set(l,d)}for(const l of Ce.settlements){const c="region:"+l.id,h=l.center,f=Ie.ground(...h),u=Yh(l,f,Jt.aspect);He[c]={label:`${l.city||""} ${l.name}`.trim(),...u};const d=document.createElement("button");d.textContent=l.name,d.dataset.settlement=l.id,d.onclick=()=>{Sn(!1),Pn(c)},d.title=`${l.city||"제주시"} ${l.name}`,s.get(l.city||"제주시").append(d);const g=d.cloneNode(!0);g.className="map-label",g.onclick=d.onclick,document.querySelector("#map-labels").append(g),bo.push({element:g,key:c,settlement:l,position:new O(h[0],f+40,h[1])})}const r=document.querySelector("#island-list");for(const l of Ce.islands||[]){const c="island:"+l.id,h=Ie.ground(...l.center);He[c]={label:l.name,...jh(l,h,Jt.aspect)};const f=document.createElement("button");if(f.dataset.island=l.id,f.textContent=l.name,f.title=Zh(l).count,f.onclick=()=>{Sn(!1),Pn(c)},r.append(f),l.name.startsWith("이름 미확인"))continue;const u=f.cloneNode(!0);u.className="map-label island-label",u.onclick=f.onclick,document.querySelector("#map-labels").append(u),bo.push({element:u,key:c,settlement:l,island:!0,position:new O(l.center[0],h+30,l.center[1])})}document.querySelector("#island-count").textContent=String(Ce.islands?.length||0),document.querySelector("#region-count").textContent=String(Ce.settlements.length),zo(!0),Gg(Ce,t),Ie.setHeightSourceVisible?.(document.querySelector("#height-evidence").checked),document.querySelector("#height-evidence").onchange=l=>{Ie.setHeightSourceVisible?.(l.target.checked),document.querySelector("#height-legend").hidden=!l.target.checked},$i=new _g({load:gg,add:(l,c)=>{Ni?.rendered?.id!==l&&Ie.addTile(l,c)},remove:l=>Ie.removeTile(l),onStatus:l=>{xn&&(document.querySelector("#map-status").textContent=l.pending?"주변 건물과 길을 불러오고 있습니다":l.failed?"일부 건물을 불러오지 못했습니다. 다른 곳으로 이동한 뒤 다시 방문해 주세요.":"")}}),Ni=new Mg({load:(l,c,h)=>Dg(l,c,Ce,h),apply:(l,c)=>Ie.addTile(l,c),restore:({id:l,localData:c,placeholder:h})=>{!h&&$i.active.has(l)?Ie.addTile(l,c):Ie.removeTile(l)},onStatus:Xc});const o=document.querySelector("#online-buildings");o.checked=!1,o.disabled=!wo,document.querySelector("#online-unavailable").hidden=wo,o.onchange=()=>{Ni.setEnabled(wo&&o.checked)},Xc({state:"off"}),document.querySelector("#offline-note").hidden=!pg,document.querySelector("#offline-note").textContent=Xh?"이 파일에는 제주도 전체와 주변 섬의 지형·건물이 들어 있어 인터넷 없이 둘러볼 수 있습니다.":"이 브라우저는 압축된 지역 건물을 열 수 없습니다. 전체 지형과 원도심 상세 지도는 인터넷 없이 둘러볼 수 있습니다.",Dr=!0;const a=()=>xg().then(l=>{Ie.setLandscapeData?.(l),Oo=[Ug,...Ig(l)];for(const c of Oo){const h="landmark:"+c.id,f=Ie.ground(...c.center);He[h]={label:c.name,...$h(c,f,Jt.aspect)};const u=document.createElement("button");u.textContent=c.name,u.onclick=()=>{Sn(!1),Pn(h)},document.querySelector("#landmark-places").append(u);const d=u.cloneNode(!0);d.className="map-label",d.onclick=u.onclick,document.querySelector("#map-labels").append(d),bo.push({element:d,key:h,settlement:c,position:new O(c.center[0],f+30,c.center[1])})}zo()}).catch(l=>console.warn("Landscape unavailable; base map remains usable",l));globalThis.requestIdleCallback?requestIdleCallback(a,{timeout:1800}):setTimeout(a,400),Pn("overview",!0),document.querySelector("#loading").hidden=!0,document.querySelector("#infill").onchange=l=>Ji?.setInfillVisible?.(l.target.checked)}catch(i){document.querySelector("#loading").textContent="제주도 지도를 불러오지 못했습니다. 페이지를 새로고침해 주세요.",console.error(i)}window.__JEJU__={renderer:ke,camera:Jt,scene:_n,controls:Qt,get city(){return As},get world(){return Rs},get arch(){return Ji},get overview(){return Ce},get region(){return Ie},get liveController(){return Ni},get tileManager(){return $i},goto:Pn,setTime:ul,presets:He,setTour:Sn,get time(){return Us},get tour(){return Jn},get regionalMode(){return xn}}}function Gg(i,t){const[e,n,s,r]=t,o=s-e,a=r-n,l=document.querySelector("#island-map");l.setAttribute("viewBox",`${e} ${n} ${o} ${a}`);for(const f of al(i)){const u=document.createElementNS("http://www.w3.org/2000/svg","polygon");u.setAttribute("points",f.reduce((d,g,x)=>d+(x%2?",":" ")+g,"")),l.append(u)}const c=i.settlements.find(f=>f.name.includes("추자"));document.querySelector("#visit-chuja").onclick=()=>{Sn(!1),c&&Pn("region:"+c.id)};const h=i.islands?.find(f=>f.name==="마라도");document.querySelector("#visit-marado").hidden=!h,document.querySelector("#visit-marado").onclick=()=>{Sn(!1),h&&Pn("island:"+h.id)},document.querySelector("#all-islands").onclick=()=>{Sn(!1),Pn("all-islands")}}function Hg(){if(!Dr||!xn)return;const i=[],t=new O,e=[...bo].sort((n,s)=>(Fo===s.key)-(Fo===n.key)||Number(s.island)-Number(n.island)||s.settlement.bounds[2]-s.settlement.bounds[0]-(n.settlement.bounds[2]-n.settlement.bounds[0]));for(const n of e){t.copy(n.position).project(Jt);const s=(t.x*.5+.5)*innerWidth,r=(-t.y*.5+.5)*innerHeight,o=Math.max(65,n.settlement.name.length*(innerWidth<600?10:11)+20),a=t.z>-1&&t.z<1&&s>o/2+8&&s<innerWidth-o/2-8&&r>110&&r<innerHeight-130&&!i.some(l=>Math.abs(l[0]-s)<(o+l[2])/2+8&&Math.abs(l[1]-r)<30);n.element.hidden=!a,a&&(n.element.style.transform=`translate(${s}px,${r}px) translate(-50%,-50%)`,i.push([s,r,o]))}}Vg();const gn=new Set;addEventListener("keydown",i=>{i.target.closest("input,textarea,select,button,summary")||(["ArrowUp","ArrowDown","ArrowLeft","ArrowRight","w","a","s","d","q","e"].includes(i.key)&&(i.preventDefault(),Lr++,gn.add(i.key),Le=null,Sn(!1)),i.key==="Escape"&&(Sn(!1),document.querySelector("#region-picker").open=!1,document.querySelector("#about").hidden=!0))});addEventListener("keyup",i=>gn.delete(i.key));addEventListener("blur",()=>gn.clear());const qc=new O(1/0,0,0),Yc=new O,jc=new O,ar=new O(-1500,2500,1e3).normalize(),qi=new O;ke.setAnimationLoop(()=>{const i=performance.now(),t=Math.min((i-Hc)/1e3,.06);if(Hc=i,or+=t,Le){Le.elapsed+=t;const c=Math.min(1,Le.elapsed/Le.duration),h=c*c*c*(c*(6*c-15)+10);Jt.position.lerpVectors(Le.from,Le.to,h),Jt.position.y+=Math.sin(Math.PI*c)*Math.min(400,Le.from.distanceTo(Le.to)*.2),Qt.target.lerpVectors(Le.targetFrom,Le.targetTo,h),c>=1&&(Le=null)}else if(Jn&&Jt.position.y>40){const c=Qt.target,h=Jt.position.clone().sub(c);h.applyAxisAngle(new O(0,1,0),t*.018),Jt.position.copy(c).add(h)}if(Jn&&(Eo+=t,Eo>15&&(Eo=0,yr=(yr+1)%6,Pn(Object.keys(He)[yr]))),gn.size){const c=Qt.target.clone().sub(Jt.position);c.y=0,c.normalize();const h=new O(-c.z,0,c.x),f=new O,u=Math.max(5,Math.min(xn?16e3:300,Jt.position.distanceTo(Qt.target)*.5))*t;(gn.has("w")||gn.has("ArrowUp"))&&f.add(c),(gn.has("s")||gn.has("ArrowDown"))&&f.sub(c),(gn.has("d")||gn.has("ArrowRight"))&&f.add(h),(gn.has("a")||gn.has("ArrowLeft"))&&f.sub(h),gn.has("q")&&(f.y+=1),gn.has("e")&&(f.y-=1),f.multiplyScalar(u),Jt.position.add(f),Qt.target.add(f)}Qt.update();const e=xn&&Ie?Ie.ground(Jt.position.x,Jt.position.z):3.2;if(Jt.position.y=Math.max(e+2.2,Jt.position.y),xn&&Ie&&!Le?Qt.target.y=ve.damp(Qt.target.y,Ie.ground(Qt.target.x,Qt.target.z),8,t):Qt.target.y=Math.max(3.4,Math.min(1500,Qt.target.y)),Dr){const c=Jt.position.distanceTo(Qt.target);Fa+=t,Na+=t,Na>.12&&(Na=0,Hg()),Fa>.65&&(Fa=0,xn&&Xh&&$i?.setWanted(qh(Ce.tiles,Le?[Le.targetTo.x,Le.targetTo.z]:[Qt.target.x,Qt.target.z],Le?Le.to.distanceTo(Le.targetTo):c)),!xn&&!Le&&(c>7e3||Math.abs(Qt.target.x)>2500||Qt.target.z>2600||Qt.target.z<-1800)&&(z0(!0),Fo="overview",document.querySelector("#current-place").textContent="제주 전체",document.querySelectorAll("[data-place]").forEach(h=>{const f=h.dataset.place==="overview";h.classList.toggle("active",f),h.setAttribute("aria-current",String(f))})))}if(Ni?.enabled&&Dr){const c=Jt.position.distanceTo(Qt.target),h=vg(Ce.tiles,[Qt.target.x,Qt.target.z]),f=h.placeholder?{buildings:[],roads:[],parks:[]}:$i.cache.get(h.tile.id);Ni.update({tile:h.tile,localData:f,placeholder:h.placeholder,pose:[Qt.target.x,Qt.target.z,Jt.position.x,Jt.position.y,Jt.position.z],eligible:wo&&xn&&!Le&&c<=5500,moving:hl||gn.size>0,now:i})}const n=Us==="night"?.035:1,s=Us==="sunset"?1:0;dn=ve.damp(dn,n,1.5,t),di=ve.damp(di,s,1.5,t),ar.set(-1500,ve.lerp(2500,450,di),1e3).normalize(),Ln.intensity=ve.lerp(.07,3.7,dn)*(1-di*.15),Ln.color.setRGB(1,ve.lerp(.87,.6,di),ve.lerp(.7,.36,di)),O0.intensity=ve.lerp(.18,1.45,dn),O0.color.setRGB(ve.lerp(.18,.7,dn),ve.lerp(.28,.85,dn),ve.lerp(.48,1,dn)),_n.fog.color.setRGB(ve.lerp(.025,.58,dn),ve.lerp(.04,.75,dn)-di*.14,ve.lerp(.075,.85,dn)-di*.25),_n.fog.density=xn?ve.clamp(.25/Math.max(5e3,Jt.position.distanceTo(Qt.target)),14e-7,45e-6):ve.lerp(26e-5,32e-5,dn);const r=Jt.position.distanceTo(Qt.target),o=Math.ceil(ve.clamp(r*.8,90,1600)/16)*16,a=o*2/2048;qi.copy(Qt.target),qi.x=Math.round(qi.x/a)*a,qi.z=Math.round(qi.z/a)*a,Ln.target.position.copy(qi),Ln.position.copy(qi).addScaledVector(ar,4500);const l=Ln.shadow.camera;Math.abs(l.right-o)>1&&(l.left=-o,l.right=o,l.top=o,l.bottom=-o,l.updateProjectionMatrix()),(qc.distanceTo(Jt.position)>1.5||Yc.distanceTo(Qt.target)>1.5||jc.distanceTo(ar)>.002)&&(ke.shadowMap.needsUpdate=!0,qc.copy(Jt.position),Yc.copy(Qt.target),jc.copy(ar)),Fg.update(or,dn,di,Jt,ar),xn?Ie?.update?.(t,or,dn,Jt):(Rs?.update?.(t,or,dn,Jt),Ji?.update?.(t,or,dn,Jt)),ke.render(_n,Jt)});
