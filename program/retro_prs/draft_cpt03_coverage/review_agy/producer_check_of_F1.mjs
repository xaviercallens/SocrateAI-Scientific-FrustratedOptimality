const mod=(a,n)=>((a%n)+n)%n; const inv=(a,n)=>{let b=mod(a,n);for(let i=1;i<n;i++)if(mod(b*i,n)===1)return i;};
for (const M of [125,625]) { const a=mod(-502*inv(286,M),M), b=mod(-477*inv(286,M),M); const seen=new Set(); let nonint=0, ffail=0, n=0;
  for(let j=0;j<M;j++){ const t=[mod(17*j*j+3*j+1,M),mod(13*j*j+9*j+2,M),mod(31*j+7,M)]; n++;
    const B=[mod(t[0]+b*t[2],M),mod(t[1]+a*t[2],M)];            // swapped top
    const h=[(t[0]+a*t[2]-B[0])/M,(t[1]+b*t[2]-B[1])/M];        // carry as in check.js (Number division)
    if(!Number.isInteger(h[0])||!Number.isInteger(h[1])) nonint++;
    const lhs=[M*(-h[0])+t[0]+a*t[2], M*(-h[1])+t[1]+b*t[2]];   // first two entries of the "monic target" left side
    if(lhs[0]!==B[0]||lhs[1]!==B[1]) ffail++; }
  console.log(`M=${M}: distinct=${n} non-integral carry=${nonint} float 'monic target' mismatch=${ffail}`); }
