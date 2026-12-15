// Local harness for the FXMSS index-width check (mine). It includes the verifier source under test
// (the node's src/crypto/shrincs.cpp, or a copy with the three BIP-363 constants) and builds stateful
// signatures with the verifier's own Hasher, so both sides use identical hashing.
#include CRYPTO_SRC
#include <iostream>
#include <random>
#include <string>
#include <vector>
using namespace shrincs;
static std::mt19937_64 rng(12345);
static Node rnd(){Node n;for(auto&c:n)c=rng();return n;}
// Build a signature in the layout whose index field is ceil(min(D, fmt_bits)/8) bytes.
static std::vector<unsigned char> make_sig(unsigned depth, uint64_t index, unsigned fmt_bits, std::vector<unsigned char>& pk,
                                           const std::vector<unsigned char>& msg, const std::vector<unsigned char>& ctx){
  Node pk_seed=rnd(), sl_root=rnd(); Hasher h{pk_seed};
  uint8_t height=255-depth;
  std::vector<Node> sk(WOTS_C_CHAIN_COUNT); for(auto&s:sk)s=rnd();
  unsigned char ends[WOTS_C_CHAINS_SIZE];
  for(unsigned i=0;i<WOTS_C_CHAIN_COUNT;++i){Node n=sk[i];for(unsigned j=0;j<WOTS_CHAIN_MAX;++j)h.Chain({.height=height,.index=index,.type=SF_WOTS_C_HASH,.word2=i,.word3=j},n);std::copy(n.begin(),n.end(),ends+i*N);}
  Node node=h.Tweaked({.height=height,.index=index,.type=SF_WOTS_C_PK},ends);
  std::vector<Node> auth(depth); for(auto&a:auth)a=rnd();
  for(unsigned level=0;level<depth;++level){uint64_t anc=ShiftRight(index,level);node=h.Parent({.height=static_cast<uint8_t>(height+level+1),.index=anc>>1,.type=SF_FXMSS_TREE},node,auth[level],anc&1);}
  Node sf_root=node; pk.assign(pk_seed.begin(),pk_seed.end()); pk.insert(pk.end(),sl_root.begin(),sl_root.end()); pk.insert(pk.end(),sf_root.begin(),sf_root.end());
  Node R=rnd();
  unsigned char leaf[9]; leaf[0]=height; WriteBE64(leaf+1,index);
  unsigned char inner[32]; CSHA256 ih; ih.Write(R.data(),N).Write(pk_seed.data(),N).Write(sf_root.data(),N).Write(leaf,9); WriteContext(ih,ctx);
  ih.Write(sl_root.data(),N).Write(msg.data(),msg.size()).Finalize(inner);
  unsigned char md[32]; CSHA256().Write(R.data(),N).Write(pk_seed.data(),N).Write(inner,32).Write(leaf,9).Finalize(md);
  uint16_t ctr=0; std::array<uint8_t,WOTS_C_CHAIN_COUNT> idx;
  for(;;++ctr){Node g=h.Grind({.height=height,.index=index,.type=SF_WOTS_C_GRIND},md,ctr);idx=Nibbles<WOTS_C_CHAIN_COUNT>(g);unsigned s=0;for(auto x:idx)s+=x;if(s==WOTS_C_CONSTANT_SUM)break;if(ctr==65535){std::cerr<<"no counter\n";exit(2);}}
  std::vector<unsigned char> sig; sig.push_back(height); sig.insert(sig.end(),R.begin(),R.end());
  size_t isz=(std::min(depth,fmt_bits)+7)/8; for(size_t i=0;i<isz;++i)sig.push_back(uint8_t(index>>(8*(isz-1-i))));
  sig.push_back(ctr>>8); sig.push_back(ctr&255);
  for(unsigned i=0;i<WOTS_C_CHAIN_COUNT;++i){Node n=sk[i];for(unsigned j=0;j<idx[i];++j)h.Chain({.height=height,.index=index,.type=SF_WOTS_C_HASH,.word2=i,.word3=j},n);sig.insert(sig.end(),n.begin(),n.end());}
  for(auto&a:auth)sig.insert(sig.end(),a.begin(),a.end());
  return sig;
}
int main(){
  std::vector<unsigned char> msg{'S','H','R','I','N','C','S'}, ctx;
  struct C{unsigned d; uint64_t i;};
  std::vector<C> cases{{1,1},{8,200},{31,(1ULL<<31)-5},{32,(1ULL<<32)-1},{33,0},{33,(1ULL<<32)-1},{33,1ULL<<32},{40,(1ULL<<40)-1},{64,(1ULL<<63)+7},{65,(1ULL<<32)-1},{100,12345},{254,0}};
  std::cout<<"build "<<NAME<<" SignatureSize(255-33)="<<SignatureSize(255-33)<<" (255-254)="<<SignatureSize(1)<<"\n";
  for(unsigned fmt: {64u,32u}) for(auto c: cases){
    if(fmt==32 && c.d>=32 && c.i>=(1ULL<<32)) continue; // not encodable with a 32-bit index
    std::vector<unsigned char> pk; auto sig=make_sig(c.d,c.i,fmt,pk,msg,ctx);
    std::cout<<"fmt"<<fmt<<" depth "<<c.d<<" index "<<c.i<<" size "<<sig.size()<<" -> "<<(Verify(msg,sig,ctx,pk)?"VALID":"invalid")<<"\n";
  }
}
