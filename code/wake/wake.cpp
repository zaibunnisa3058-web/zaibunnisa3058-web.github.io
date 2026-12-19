// Cylinder wake in a channel. Compile with a C++17 compiler.
// D2Q9, two relaxation times. Dimensions follow the DFG 2D 2 test.
// Run in its own output directory: ./wake cells_per_diameter lattice_speed end_seconds
#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
using Real = double;
struct Link {int i, k; double q;};
constexpr int ex[]={0,1,0,-1,0,1,-1,-1,1};
constexpr int ey[]={0,0,1,0,-1,1,1,-1,-1};
constexpr int opposite[]={0,3,4,1,2,7,8,5,6};
constexpr double wt[]={4./9,1./9,1./9,1./9,1./9,1./36,1./36,1./36,1./36};
int main(int argc, char** argv){
 if(argc!=4 && argc!=5){cerr<<"usage: wake N U_lattice duration_seconds [frames]\n";return 1;}
 const int n=stoi(argv[1]); const double U=stod(argv[2]), end=stod(argv[3]);
 if(n<10||n>100||n%10||U<=0||U>.06||end<=0) return 1;
 const double dx=.1/n,dt=U*dx, nu=U*n/100., plus=1./(.5+3*nu),minus=1./(.5+(3./16)/(3*nu));
 const int nx=22*n+1, ny=n*41/10, pitch=nx+2, len=(ny+2)*pitch;
 auto id=[pitch](int x,int y){return (y+1)*pitch+x+1;};
 const int start=id(0,0), last=id(nx-1,ny-1);
 array<vector<Real>,9> a,b;
 int off[9];
 for(int j=0;j<9;j++){a[j].assign(len,wt[j]);b[j]=a[j];off[j]=ex[j]+pitch*ey[j];}
 vector<bool> solid(len,false);
 vector<int> cylinder;
 vector<Link> links;
 for(int y=0;y<ny;y++)for(int x=0;x<nx;x++){
   const double X=x-2*n,Y=y+.5-2*n;
   if(X*X+Y*Y<=.25*n*n){solid[id(x,y)]=true;cylinder.push_back(id(x,y));}
 }
 for(int i:cylinder)for(int k=1;k<9;k++){
   int f=i-off[k]; if(solid[f])continue;
   double X=f%pitch-1-2*n,Y=f/pitch-.5-2*n;
   double h=X*ex[k]+Y*ey[k],r=ex[k]*ex[k]+ey[k]*ey[k];
   double q=(-h-sqrt(h*h-r*(X*X+Y*Y-.25*n*n)))/r;
   if(!(q>0&&q<=1.0000001)||solid[f-off[k]])return 2;
   links.push_back({f,k,q});
 }
 ofstream ts("trace.csv");
 ts<<"time_s,probe_a_m_s,probe_b_m_s,mass_in_kg_s_m,mass_out_kg_s_m\n"<<setprecision(12);
 const int steps=lround(end/dt), sample=max(1,int(lround(.002/dt)));
 for(int t=1;t<=steps;t++){
   // Pull streaming from postcollision data. Padded cells are never used as physical nodes.
   for(int j=0;j<9;j++)copy(a[j].begin()+start-off[j],a[j].begin()+last+1-off[j],b[j].begin()+start);
   for(int x=0;x<nx;x++){
     int lo=id(x,0),hi=id(x,ny-1);
     for(int k:{2,5,6}) b[k][lo]=a[opposite[k]][lo];
     for(int k:{4,7,8}) b[k][hi]=a[opposite[k]][hi];
   }
   // Interpolated bounce back with the exact intersection of each cut link.
   for(const auto &l:links){
     int i=l.i,k=l.k,o=opposite[k];double q=l.q;
     b[o][i]=q<.5 ? 2*q*a[k][i]+(1-2*q)*a[k][i-off[k]]
                   : (a[k][i]+(2*q-1)*a[o][i])/(2*q);
   }
   // Keep unused interior points at rest.
   for(int i:cylinder)for(int k=0;k<9;k++)b[k][i]=wt[k];
   double ramp=.5-.5*cos(acos(-1.)*min(1.,t*dt));
   for(int y=0;y<ny;y++){
     int i=id(0,y),w=id(nx-1,y);
     double s=(y+.5)/ny,u=6*U*s*(1-s)*ramp;
     double rho=(b[0][i]+b[2][i]+b[4][i]+2*(b[3][i]+b[6][i]+b[7][i]))/(1-u);
     b[1][i]=b[3][i]+(2./3)*rho*u;
     b[5][i]=b[7][i]-.5*(b[2][i]-b[4][i])+rho*u/6;
     b[8][i]=b[6][i]+.5*(b[2][i]-b[4][i])+rho*u/6;
     // Unit density outlet with velocity and nonequilibrium populations extrapolated
     // from the immediately upstream node.
     double rho0=0;for(int k=0;k<9;k++)rho0+=b[k][w-1];
     double ux=(b[1][w-1]-b[3][w-1]+b[5][w-1]-b[6][w-1]-b[7][w-1]+b[8][w-1])/rho0;
     double uy=(b[2][w-1]-b[4][w-1]+b[5][w-1]+b[6][w-1]-b[7][w-1]-b[8][w-1])/rho0;
     for(int k=0;k<9;k++){
       const double e=ex[k]*ux+ey[k]*uy;
       b[k][w]=b[k][w-1]+(1-rho0)*wt[k]*(1+3*e+4.5*e*e-1.5*(ux*ux+uy*uy));
     }
   }
   // Optional last shedding cycle for playback, 36 samples at 30 nodes per D.
   // Window = 2489 steps (~0.33187 s), chosen from the measured frequency.
   if(argc==5 && string(argv[4])=="frames" && n==30 && U==.04 &&
      t>=steps-2489 && t<steps){
     for(int frame=0;frame<36;frame++){
       if(t!=steps-2489+lround(frame*2489./36))continue;
       ofstream snap("frame"+to_string(frame)+".bin",ios::binary);
       for(int y=0;y<ny;y++)for(int x=0;x<303;x++){
         int i=id(x,y); double r=0,m=0,v=0;
         for(int k=0;k<9;k++){r+=b[k][i];m+=ex[k]*b[k][i];v+=ey[k]*b[k][i];}
         double uv[2]={m/(r*U),v/(r*U)};
         snap.write(reinterpret_cast<char*>(uv),sizeof(uv));
       }
     }
   }
   if(t%sample==0 || t==steps){
     auto moment=[&](int i){
       double r=0,m=0,v=0;
       for(int k=0;k<9;k++){r+=b[k][i];m+=ex[k]*b[k][i];v+=ey[k]*b[k][i];}
       return array<double,3>{r,m/U,v/U};
     };
     auto probe=[&](int x){
       auto q=moment(id(x,2*n)),p=moment(id(x,2*n-1));
       return .5*(p[2]/p[0]+q[2]/q[0]);
     };
     double inlet=0,outlet=0;
     for(int y=0;y<ny;y++){inlet+=moment(id(0,y))[1]*dx;outlet+=moment(id(nx-1,y))[1]*dx;}
     if(!isfinite(inlet+outlet))return 3;
     ts<<t*dt<<','<<probe(5*n)<<','<<probe(8*n)<<','<<inlet<<','<<outlet<<'\n';
     if(t==steps){
       ofstream field("field.csv");field<<"x_m,y_m,solid,rho_kg_m3,u_m_s,v_m_s\n"<<setprecision(10);
       for(int y=0;y<ny;y++)for(int x=0;x<nx;x++){
         int i=id(x,y);auto q=moment(i);
         field<<x*dx<<','<<(y+.5)*dx<<','<<solid[i]<<','<<q[0]<<','<<q[1]/q[0]<<','<<q[2]/q[0]<<'\n';
       }
     }
   }
   // Symmetric and antisymmetric parts of collision, in lattice units.
   for(int y=0;y<ny;y++){
    int l=id(0,y);
    #pragma omp simd
    for(int i=l;i<l+nx;i++){
     double r=b[0][i]+b[1][i]+b[2][i]+b[3][i]+b[4][i]+b[5][i]+b[6][i]+b[7][i]+b[8][i];
     double u=(b[1][i]-b[3][i]+b[5][i]-b[6][i]-b[7][i]+b[8][i])/r;
     double v=(b[2][i]-b[4][i]+b[5][i]+b[6][i]-b[7][i]-b[8][i])/r;
     double z=1-1.5*(u*u+v*v);
     a[0][i]=b[0][i]+plus*(wt[0]*r*z-b[0][i]);
     auto relax=[&](int k,int j,double c){
       const double sum=.5*(b[k][i]+b[j][i]),dif=.5*(b[k][i]-b[j][i]);
       const double eq=sum+plus*(wt[k]*r*(z+4.5*c*c)-sum);
       const double odd=dif+minus*(3*wt[k]*r*c-dif);
       a[k][i]=eq+odd; a[j][i]=eq-odd;
     };
     relax(1,3,u);relax(2,4,v);relax(5,7,u+v);relax(6,8,v-u);
    }
   }
 }
 cout<<n<<" cells across D, "<<steps<<" steps of "<<dt<<" s\n";
}
