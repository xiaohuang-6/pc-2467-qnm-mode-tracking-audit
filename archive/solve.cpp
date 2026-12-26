#include<bits/stdc++.h>
#include<omp.h>
using namespace std;
constexpr double pi=M_PI;
double sq(double x){return x*x;}

int main(int argc,char**argv){
 int id=atoi(argv[1]),t=atoi(argv[2]);bool test=argc>4;
 int n=test?8:2048;vector<string> rows(n);
 #pragma omp parallel for schedule(dynamic)
 for(int i=0;i<n;i++){
  mt19937_64 gen(((uint64_t)id<<32)+((uint64_t)t<<24)+i);
  uniform_real_distribution<double> uni; normal_distribution<double> norm;
  auto U=[&](){return uni(gen);};auto G=[&](){return norm(gen);};
  ostringstream s;s<<setprecision(11)<<'[';int col=0;
  auto put=[&](double a){if(col++)s<<',';s<<a;};

 double u=U(),v=U(),z=0,a=0,b=0,c=0,d=0;
 if(id==982){
 z=pow(10.,-3-t);double spin=.95*u;int N=test?512:65536;
 for(int j=0;j<N;j++){double r=7+10.*(j+.5)/N,x=1/r,p=x*sqrt(x),D=1-3*x+2*spin*p;
 double Er=x*x*(1-6*x+8*spin*p-3*spin*spin*x)/(2*pow(D,1.5));
 double w=2*p/(1+spin*p)*Er/(6.4*pow(x,5))*10/N,g=(1-2*v)*p+x;
 a+=w/z;b-=w*g/(1+z*g);c-=w*g/(1+.5*z*g);}
 d=abs(c-b)/max(1.,abs(c));}
 else if(id==2462){
 z=10+15*t;a=2+4*u;c=pow(10.,-5+4*v);double best=1e100;
 int N=test?128:768;vector<double> y(N),m(N);
 for(int j=0;j<N;j++){double x=z+120.*j/N;m[j]=exp(-.085*x)*cos(.55*x);y[j]=m[j]+c*pow(1+x/20,-a)+.3*exp(-.24*x)*sin(.51*x)+1e-7*G();}
 for(int k=0;k<=160;k++){double p=1+k/25.,A=0,B=0,C=0,D=0,E=0,F=0;
 for(int j=0;j<N;j++){double h=pow(1+(z+120.*j/N)/20,-p);A+=sq(m[j]);B+=m[j]*h;C+=h*h;D+=y[j]*m[j];E+=y[j]*h;F+=y[j]*y[j];}
 double l=(C*D-B*E)/(A*C-B*B),r=(A*E-B*D)/(A*C-B*B),err=F-l*D-r*E;
 if(err<best)best=err,b=p,d=r;}}
 else{using Z=complex<double>;z=.0025*(1+t);c=100;
 auto track=[&](int N){Z p(.53,-.1);
 for(int j=0;j<=N;j++){double x=1.*j/N;Z h(.53+.4*x,-.1+.04*x),l(.64+.2*x,-.07-.05*u*x),g=z*Z(1.,v)*x;
 Z m=(h+l)*.5,k=sqrt(.25*(h-l)*(h-l)+g*g);c=min(c,2*abs(k));p=abs(m+k-p)<abs(m-k-p)?m+k:m-k;}return p;};
 Z P=track(test?128:8192);a=P.real();b=P.imag();d=abs(track(32)-P);}
 for(double x:{u,v,z,a,b,c,d})put(x);
  rows[i]=s.str()+"]";
 }
 ofstream f(argv[3]);f<<R"({"pc":)"<<id<<R"(,"task":)"<<t<<R"(,"columns":["u","v","scale","A","B","C","D"],"rows":[)";
 for(int i=0;i<n;i++)f<<(i?",":"")<<rows[i];f<<"]}\n";
}
