#include<bits/stdc++.h>
#define double long double
using namespace std;
inline int read(){char c=getchar();int f=1,ans=0;while(c<48||c>57) f=(c==45?f=-1:1),c=getchar();while(c>=48&&c<=57) ans=(ans<<1)+(ans<<3)+(c^48),c=getchar();return ans*f;}
const int N=2e5+10;
int n,a[N];
inline void solve(){
	n=read();
	for (int i=1;i<=n;i++) a[i]=read();
	int ans=0;
	for (int i=1;i<=n;i++){
		int sum=a[i],mx=a[i];
		for (int j=i+1;j<=min(n,i+7500);j++){
			sum^=a[j],mx=max(mx,a[j]);
//			cout <<i<<" "<<j<<" "<<(sum&mx)<<endl;
			ans=max(ans,sum&mx);
		}
	}
	printf("%d\n",ans);
}
int main(){
	int T=read();
	while(T--) solve();
    return 0;
}
