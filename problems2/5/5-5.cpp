#include<bits/stdc++.h>
#define ll long long
#define mdd 998244353
using namespace std;
ll n,m,t,a[300005],p[300005],st[300005][20],x,y,now,cyh,s[1000005][3];
ll max(ll x,ll y){return x<y?y:x;}
vector<ll>vis;
ll deal(ll l,ll r,ll tar)
{

    if(r==l+1)return 0;
    l++;
    ll len=__bit_width(r-l+1);
    return(tar==(tar&max(st[l][len-1],st[r-(1<<(len-1))+1][len-1])));
}

ll ck(ll x)
{
    ll aa,cc;
    cc=vis.size();
    for(int i=0;i<cc;i++)s[vis[i]][0]=s[vis[i]][1]=s[vis[i]][2]=-1;
    vis.clear();
    vis.push_back(0);
    s[0][0]=0;
    for(int i=1;i<=n;i++)
    {
        aa=p[i]&now;
        if(s[now-aa][0]!=-1){if(deal(s[now-aa][0],i,now))return 1;}
        if(s[now-aa][1]!=-1){if(deal(s[now-aa][1],i,now))return 1;}
        if(s[now-aa][2]!=-1){if(deal(s[now-aa][2],i,now))return 1;}
        vis.push_back(aa);
        s[aa][2]=s[aa][1];s[aa][1]=s[aa][0];s[aa][0]=i;
    }

    cc=vis.size();
    for(int i=0;i<cc;i++)s[vis[i]][0]=s[vis[i]][1]=s[vis[i]][2]=-1;
    vis.clear();
  //  if(x==7) for(int i=0;i<=16;i++)cout<<s[i][0]<<endl;
    vis.push_back(p[n]&now);
    s[p[n]&now][0]=n;
    for(int i=1;i<=n;i++)
    {
        aa=p[n-i]&now;
        if(s[now-aa][0]!=-1){if(deal(n-i,s[now-aa][0],now))return 1;}
        if(s[now-aa][1]!=-1){if(deal(n-i,s[now-aa][1],now))return 1;}
        if(s[now-aa][2]!=-1){if(deal(n-i,s[now-aa][2],now))return 1;}
        vis.push_back(aa);
        s[aa][2]=s[aa][1];s[aa][1]=s[aa][0];s[aa][0]=n-i;
    }

    return 0;
}
int main()
{
    ios::sync_with_stdio(false);
    cin.tie(0);
    cin>>t;
    vis.clear();
    for(int i=0;i<=300000;i++)s[i][0]=s[i][1]=s[i][2]=-1;
    for(int ii=1;ii<=t;ii++)
    {
        cin>>n;
        p[0]=0;
        for(int i=1;i<=n;i++)
        {
            cin>>a[i];
            p[i]=a[i]^p[i-1];
        }
        for(int i=1;i<=n;i++)st[i][0]=a[i];
        for(int j=1;j<=18;j++)
            for(int i=1;i<=n;i++)
            {
                st[i][j]=max(st[i][j-1],st[i+(1ll<<(j-1))][j-1]);
            }
        now=0;
        for(int cyh=17;cyh>=0;cyh--)
        {
            now=now+(1<<cyh);
            if(!ck(now))now-=(1<<cyh);
           // cout<<now<<endl;
        }
        cout<<now<<'\n';

    }
    return 0;
}
