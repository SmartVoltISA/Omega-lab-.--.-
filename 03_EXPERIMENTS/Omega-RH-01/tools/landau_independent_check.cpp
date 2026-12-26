// Independent long-double check of selected Landau sums.
// Input is the uncompressed Odlyzko zeros6 text file, one ordinate per line.
// Compile: g++ -O3 -std=c++17 landau_independent_check.cpp -o landau_check
#include <cmath>
#include <complex>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>
int main(int argc,char**argv){
 if(argc!=2){std::cerr<<"usage: landau_check zeros6.txt\n";return 2;}
 const std::vector<int> ns={2,3,4,5,6,7,10,30,64,100};
 std::vector<std::complex<long double>> sums(ns.size(),{0.0L,0.0L});
 std::vector<long double> logs; for(int n:ns) logs.push_back(logl((long double)n));
 std::ifstream f(argv[1]); if(!f){std::cerr<<"cannot open input\n";return 2;}
 std::string line; long double gamma; unsigned long long count=0;
 while(std::getline(f,line)){
  try{gamma=stold(line);}catch(...){continue;}
  ++count;
  for(size_t i=0;i<ns.size();++i){
   long double a=logs[i]*gamma;
   sums[i]+=std::complex<long double>(cosl(a),sinl(a));
  }
 }
 std::cout<<"count="<<count<<"\n"<<std::setprecision(18);
 for(size_t i=0;i<ns.size();++i){
  auto z=sums[i]*sqrtl((long double)ns[i]);
  std::cout<<ns[i]<<" "<<(double)z.real()<<" "<<(double)z.imag()<<" "<<(double)abs(z)<<"\n";
 }
}
