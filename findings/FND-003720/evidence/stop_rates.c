// Stop-level rates at the grinding bound: PORS+FP octopus with the step-7f stop, uniform indices. Written by the independent reviewer subagent (claude-fable-5-2) and checked line by line against pors_early_stop.py.
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#define T 9245141u
#define B 24
#define K 6
static uint64_t s0,s1;
static inline uint64_t rnd(void){uint64_t x=s0,y=s1;s0=y;x^=x<<23;s1=x^y^(x>>17)^(y>>26);return s1+y;}
static int cmp(const void*a,const void*b){uint32_t x=*(uint32_t*)a,y=*(uint32_t*)b;return x<y?-1:x>y;}
// returns |A|, sets *stop; nostop: |A| if only stopping at root
static int oct(uint32_t*idx,int*stop,int*Afull){
  uint32_t S=T-(1u<<(B-1)); uint32_t I[K],P[K],N[K]; int nI=0,nP=0,A=0; *stop=-1; int Astop=-1;
  for(int j=0;j<K;j++){ if(idx[j]<2*S) I[nI++]=idx[j]; else P[nP++]=idx[j]-S; }
  for(int lvl=0;lvl<B;lvl++){
    int n=0,i=0;
    while(i<nI){ uint32_t v=I[i]; if(i+1<nI && I[i+1]==(v^1)) i+=2; else {A++; i++;} N[n++]=v>>1; }
    for(i=0;i<n;i++) I[i]=N[i]; nI=n; for(i=0;i<nP;i++) I[nI++]=P[i]; nP=0;
    if(nI==1 && I[0]==0 && *stop<0){ *stop=lvl+1; Astop=A; }
  }
  *Afull=A; return Astop;
}
int main(int argc,char**argv){
  uint64_t n=strtoull(argv[1],0,10); s0=0x9E3779B97F4A7C15ull^strtoull(argv[2],0,10); s1=0xD1B54A32D192ED03ull;
  uint64_t pass=0,passfull=0, lv[B+1]={0}, hist[4][B+1]={{0}}, cnt[4]={0}; int thr[4]={91,100,105,110};
  for(uint64_t it=0;it<n;it++){
    uint32_t idx[K]; int k=0;
    while(k<K){ uint32_t c=(uint32_t)(rnd()>>40); if(c>=T) continue; int d=0; for(int j=0;j<k;j++) if(idx[j]==c) d=1; if(!d) idx[k++]=c; }
    qsort(idx,K,4,cmp); int st,Af; int A=oct(idx,&st,&Af);
    lv[st]++;
    for(int q=0;q<4;q++) if(A<=thr[q]){cnt[q]++; hist[q][st]++;}
    if(Af<=91) passfull++;
  }
  printf("n=%llu\nall: ",(unsigned long long)n); for(int l=B;l>=18;l--) printf("L%d=%.5f ",l,(double)lv[l]/n); printf("\n");
  for(int q=0;q<4;q++){ printf("|A|<=%d: n=%llu (1 in %.0f) ",thr[q],(unsigned long long)cnt[q],(double)n/cnt[q]); double d=1; for(int l=B;l>=1;l--) if(hist[q][l]){double p=(double)hist[q][l]/cnt[q]; d-=p*p; printf("L%d=%llu(%.3f) ",l,(unsigned long long)hist[q][l],p);} printf(" differ=%.3f\n",d); }
  printf("root-only-stop rule: |A|<=91 count=%llu (1 in %.0f)\n",(unsigned long long)passfull,(double)n/(passfull?passfull:1));
  return 0;
}
