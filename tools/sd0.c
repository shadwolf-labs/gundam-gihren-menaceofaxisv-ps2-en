// SD0 packing of the game's files (see tools/sd0.py). Built into work/sd0.dll with gcc -O2 -shared.
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#define X __declspec(dllexport)
X int sd0_unpack(const uint8_t*s,int sn,uint8_t*o,int left){          // -> bytes read, or <0
  const uint8_t*b=s,*e=s+sn;uint8_t*o0=o,*oe=o+left;
  for(;;){ if(b>=e)return -1; int f=*b++,t=8;
    while(f){ if(f&1){ int a=*b++,c=*b++,n=a&15;
        if(n==2){n=(c<<4|a>>4)+18; if(b+n>e||o+n>oe)return -2; memcpy(o,b,n);o+=n;b+=n;left-=n;}
        else if(n==1){n=(a>>4)+3; if(o+n>oe)return -3; memset(o,c,n);o+=n;left-=n;}
        else { int d=c<<4|a>>4; if(!n)n=*b+++16; if(!d||o-d<o0||o+n>oe)return -4; left-=n; while(n--){*o=o[-d];o++;} } }
      else { if(o>=oe)return -5; *o++=*b++; left--; }
      f>>=1;t--; }
    if(t<left){ left-=t; while(t-->0)*o++=*b++; }
    else { while(left-->0)*o++=*b++; return b-s; } } }
X int sd0_pack(const uint8_t*d,int n,uint8_t*out){                    // optimal parse, -> packed length
  int *cost=malloc((n+1)*4),*ml=malloc((n+1)*4),*md=malloc((n+1)*4),*tk=malloc((n+1)*4);
  int *head=malloc(65536*4),*prev=malloc((n+1)*4); memset(head,255,65536*4);
  for(int i=0;i<n;i++){ int bl=0,bd=0; if(i+2<n){ int h=(d[i]*2654435u^d[i+1]*40503u^d[i+2]*257u)&65535; int m=n-i; if(m>271)m=271;
      for(int j=head[h];j>=0&&i-j<=4095;j=prev[j]){ if(bl&&d[j+bl]!=d[i+bl])continue; int k=0; while(k<m&&d[j+k]==d[i+k])k++; if(k>bl){bl=k;bd=i-j;if(k==m)break;} }
      prev[i]=head[h];head[h]=i; } ml[i]=bl;md[i]=bd; }
  // raw runs: q = min over j of cost[j]+8j with j>=i+18 and j<=i+18+4095 -> monotone deque
  int *dq=malloc((n+1)*4),a=0,z=0; cost[n]=0;
  for(int i=n-1;i>=0;i--){ int c=cost[i+1]+9,t=1<<16; 
    int r=1; while(r<18&&i+r<n&&d[i+r]==d[i])r++;
    for(int k=3;k<=r;k++) if(cost[i+k]+17<c){c=cost[i+k]+17;t=2<<16|k;}
    for(int k=3;k<=ml[i]&&k<16;k++) if(cost[i+k]+17<c){c=cost[i+k]+17;t=3<<16|k;}
    for(int k=16;k<=ml[i];k++) if(cost[i+k]+25<c){c=cost[i+k]+25;t=3<<16|k;}
    int j=i+18; if(j<=n){ while(z>a&&cost[dq[z-1]]+8LL*dq[z-1]>=cost[j]+8LL*j)z--; dq[z++]=j; }
    while(z>a&&dq[a]>i+18+4095)a++;
    if(z>a){ int k=dq[a]-i; if(cost[i+k]+17+8*k<c){c=cost[i+k]+17+8*k;t=4<<16|k;} }
    cost[i]=c;tk[i]=t; }
  int o=0,fp=-1,bit=8,i=0;
  while(i<n){ if(bit==8){fp=o++;out[fp]=0;bit=0;} int t=tk[i]>>16,k=tk[i]&65535;
    if(t==1)out[o++]=d[i++];
    else { out[fp]|=1<<bit;
      if(t==2){out[o++]=(k-3)<<4|1;out[o++]=d[i];}
      else if(t==3){int q=md[i];int lo=k<16?k:0;out[o++]=(q&15)<<4|lo;out[o++]=q>>4;if(k>=16)out[o++]=k-16;}
      else {int q=k-18;out[o++]=(q&15)<<4|2;out[o++]=q>>4;memcpy(out+o,d+i,k);o+=k;}
      i+=k; }
    bit++; }
  if(bit==8||!n){ /* decoder stops by itself when nothing is left */ }
  free(cost);free(ml);free(md);free(tk);free(head);free(prev);free(dq); return o; }
