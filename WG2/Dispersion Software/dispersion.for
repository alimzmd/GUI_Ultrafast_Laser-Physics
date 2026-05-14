c       program dispersion.for
c
        real*8 parnon,xi,ftol,fret,func,dummy,psi4,psi2,
     *     psi3,dgstr,dgcmp,gamstr,gamcmp,lstretch,lcomp,
     *     gratingstr,gratingcmp,pi
        integer icomment,npass,n1,n2
        parameter(nonpar=2,ftol=1.e-2)
        dimension xi(1:nonpar,1:nonpar),parnon(1:nonpar)
        external func
        common / loop / psi2,psi3,psi4
        common / comment / icomment
        common / passes / npass
	common / parameters / dgstr,dgcmp,gamstr,gamcmp,
     *      lstretch,lcomp,n2
c
	open(unit=8,file='input.dat',status='unknown')
        open(unit=12,file='results.dat',status='unknown')
c
	pi=4.*atan(1.)
	read(8,*)gratingstr
	read(8,*)gratingcmp
	read(8,*)gamstr
	read(8,*)gamcmp	
	read(8,*)lstretch
	read(8,*)lcomp
	read(8,*)n1
	read(8,*)n2
        dgstr=1000./gratingstr
        dgcmp=1000./gratingcmp
	gamstr=gamstr*pi/180.
	gamcmp=gamcmp*pi/180.
c
        do 300 npass=1,n1
        parnon(1)=gamcmp
        parnon(2)=lcomp
        icomment=0
        dummy=func(parnon)
c       write(6,10)dummy
10      format(e14.7)
        do 20 i=1,nonpar
        do 15 j=1,nonpar
        xi(i,j)=0.
        if(i.eq.j)xi(i,j)=1.e-1
15      continue
20      continue
        icomment=0
        call powell(parnon,xi,nonpar,nonpar,ftol,iter,fret)
	   if(npass.eq.1)write(12,21)"Passes      Gamma-"//
     *     "comp        L-comp             Psi2              "//
     *     "Psi3              Psi4"
21	format(a90)
        write(12,30)npass,180.*parnon(1)/pi,parnon(2),
     *     psi2,psi3,psi4
        icomment=1
c	   write(13,31)npass
        dummy=func(parnon)
30      format(i5,7f18.8)
31 	   format(/,"npass =",i5)
300     continue
        stop ' '
        end
c
c
c
        function func(parnon)
c
        real*8 lambda,tnref,
     *     fnref,tdis2,tdis3,tdis4,fdis2,fdis3,fdis4,
     *     fprism2,fprism3,l1,l2,knref,kdis2,kdis3,kdis4,
     *     dgstr,dgcmp,gamstr,gstr2,gstr3,pi,gcmp2,gcmp3,gamcmp,
     *     gstr4,bnref,bdis2,bdis3,bdis4,fprism4,
     *     cnref,cdis2,cdis3,cdis4,gcmp4,omega,timestep,
     *     omegastep,time,psi,lstretch,lcomp,parnon,func,
     *     psi2,psi3,psi4,lsaff,lfused,lcalc,lbk,lkdp
        integer i,n,icomment,npass
        parameter(nonpar=2)
        complex*16 eps,sum
        dimension lambda(0:2100),tnref(0:2100),fnref(0:2100),
     *     tdis2(0:2100),tdis3(0:2100),tdis4(0:2100),
     *     fdis2(0:2100),fdis3(0:2100),fdis4(0:2100),
     *     fprism2(0:2100),fprism3(0:2100),knref(0:2100),
     *     kdis2(0:2100),kdis3(0:2100),kdis4(0:2100),
     *     gstr2(0:2100),gstr3(0:2100),gcmp2(0:2100),
     *     gcmp3(0:2100),gstr4(0:2100),bnref(0:2100),
     *     bdis2(0:2100),bdis3(0:2100),bdis4(0:2100),
     *     cnref(0:2100),cdis2(0:2100),cdis3(0:2100),
     *     cdis4(0:2100),gcmp4(0:2100),eps(-2000:2000),
     *     sum(-2000:2000),parnon(1:nonpar),fprism4(0:2100)
	common / parameters / dgstr,dgcmp,gamstr,gamcmp,
     *      lstretch,lcomp,n2
        common / loop / psi2,psi3,psi4
        common / comment / icomment
        common / passes / npass
c
        pi=4.*atan(1.)
        l1=.7900
        l2=.8100
        n=20
        gamcmp=parnon(1)
        lcomp=parnon(2)
        lsaff=2.*2.*npass
        lfused=0.
        lkdp=2.*2.*npass
        lcalc=0.
        lbk=0.5*2.*npass
c
c
c       tnref = refractive index ti-sa (mat=1)
c       tdis2-tdis4 = dispersion parameters ti-sa
c       fnref = refractive index fused silica (mat=2)
c       fdis2-fdis4 = dispersion paramters fused silica
c       fprism2-fprism3 = dispersion fused silica prism pair
c       bnref = refractive index bk-7 (mat=3)
c       bdis2-bdis4 = dispersion paramters bk-7
c       knref = refractive index kdp (mat=4)
c       kdis2-kdis4 = dispersion paramters kdp
c       cnref = refractive index calcite (mat=5)
c       cdis2-cdis4 = dispersion parameters calcite
c
        call refrac(1,l1,l2,n,tnref)
        call dismat(l1,l2,n,tnref,tdis2,tdis3,tdis4)
        call refrac(2,l1,l2,n,fnref)
        call dismat(l1,l2,n,fnref,fdis2,fdis3,fdis4)
        call disprism(l1,l2,n,fnref,fprism2,fprism3,fprism4)
        call refrac(3,l1,l2,n,bnref)
        call dismat(l1,l2,n,bnref,bdis2,bdis3,bdis4)
        call refrac(4,l1,l2,n,knref)
        call dismat(l1,l2,n,knref,kdis2,kdis3,kdis4)
        call refrac(5,l1,l2,n,cnref)
        call dismat(l1,l2,n,cnref,cdis2,cdis3,cdis4)
        call grating(l1,l2,n,dgstr,gamstr,gstr2,gstr3,gstr4)
        call grating(l1,l2,n,dgcmp,gamcmp,gcmp2,gcmp3,gcmp4)
c
        if(icomment.ne.1)goto 501
        do 500 i=3,n-3
        lambda(i)=l1+(l2-l1)/n*i
500     continue
510     format(6f16.7)
501     continue
c
        i=10
        psi2=tdis2(i)*lsaff+fdis2(i)*lfused+bdis2(i)*lbk+
     *   kdis2(i)*lkdp+cdis2(i)*lcalc+gstr2(i)*lstretch-gcmp2(i)*lcomp
        psi3=tdis3(i)*lsaff+fdis3(i)*lfused+bdis3(i)*lbk+
     *   kdis3(i)*lkdp+cdis3(i)*lcalc+gstr3(i)*lstretch-gcmp3(i)*lcomp
        psi4=tdis4(i)*lsaff+fdis4(i)*lfused+bdis4(i)*lbk+
     *   kdis4(i)*lkdp+cdis4(i)*lcalc+gstr4(i)*lstretch-gcmp4(i)*lcomp
1200    continue
        func=100.*psi2**2+psi3**2
c        +psi4**2
        return
        end
c
c
        subroutine refrac(mat,l1,l2,n,ref)
c       *****************
        real*8 l1,l2,a1,a2,a3,l12,l22,l32,ref,lambda,a31,a32,
     *     a33,b31,b32
        integer n,mat
        dimension ref(0:2000),lambda(0:2000)
c
c       Parameters for Ti:Sapphire
c       --------------------------
c
        if(mat.ne.1)goto 10
        a1=1.023798
        a2=1.058264
        a3=5.280792
        l12=.00377588
        l22=.0122544
        l32=321.3616
10      continue
c
c       Parameters for fused silica
c       ---------------------------
c
        if(mat.ne.2)goto 11
        a1=0.6961663
        a2=0.4079426
        a3=0.8974794
        l12=.0684043**2
        l22=.1162414**2
        l32=9.896161**2
11      continue
c
c       Parameters for BK-7
c       -------------------
c
        if(mat.ne.3)goto 12
        a1=1.03961212
        a2=0.231792344
        a3=1.01046945
        l12=6.00069867e-3
        l22=2.00179144e-2
        l32=1.03560653e2
12      continue
c
        if(mat.ge.4)goto 20
        do 100 i=0,n
        lambda(i)=l1+(l2-l1)/n*i
        ref(i)=sqrt(1.+(lambda(i)**2)
     *   *(a1/(lambda(i)**2-l12)+a2/(lambda(i)**2-l22)+
     *     a3/(lambda(i)**2-l32)))
90      format(2f14.6)
100     continue
        goto 200
c
20      continue
c
c       Parameters for kdp
c       ------------------
c
        if(mat.ne.4)goto 21
        a31=1.661145
        a32=0.586015
        a33=0.691194
        b31=0.016017
        b32=30.
c
        do 101 i=0,n
        lambda(i)=l1+(l2-l1)/n*i
        ref(i)=sqrt(a31+(lambda(i)**2)*(a32/((lambda(i)**2)-b31)+
     *     a33/((lambda(i)**2)-b32)))
c        write(7,90)lambda(i),ref(i)
101     continue
        goto 200
21      continue
c
        if(mat.ne.5)goto 22
        do 102 i=0,n
        lambda(i)=l1+(l2-l1)/n*i
        ref(i)=sqrt(1.+
     *     0.8559*(lambda(i)**2)/(lambda(i)**2-(.05882**2))+
     *     0.8391*(lambda(i)**2)/(lambda(i)**2-(.141**2))+
     *     0.0009*(lambda(i)**2)/(lambda(i)**2-(.197**2))+
     *     0.6845*(lambda(i)**2)/(lambda(i)**2-(7.005**2)))
102     continue
22      continue
c
200     continue
        return
        end
c
c
        subroutine dismat(l1,l2,n,ref,dis2,dis3,dis4)
c       *****************
        real*8 l1,l2,ref,dnref2,dnref3,dnref4,dis2,dis3,
     *     dis4,lambda,c
        integer n
        dimension ref(0:2000),dnref2(0:2000),
     *     dnref3(0:2000),dnref4(0:2000),dis2(0:2000),
     *     dis3(0:2000),dis4(0:2000),lambda(0:2000)
c
        c=0.299792458
c
        do 100 i=3,n-3
        lambda(i)=l1+(l2-l1)/n*i
        h=(l2-l1)/n
        dnref2(i)=(-ref(i-2)+16.*ref(i-1)-30.*ref(i)+
     *     16.*ref(i+1)-ref(i+2))/12./(h**2)
        dnref3(i)=(-ref(i-2)+2.*ref(i-1)-2.*ref(i+1)+
     *     ref(i+2))/2./(h**3)
        dnref4(i)=(ref(i-3)-2.*ref(i-2)-ref(i-1)+
     *     4.*ref(i)-ref(i+1)-2.*ref(i+2)+ref(i+3))/
     *     4./(h**4)
        dis2(i)=(lambda(i)**3)*1.e4/8./atan(1.)/(c**2)*dnref2(i)
        dis3(i)=-(lambda(i)**4)*1.e4/64./(atan(1.)**2)/(c**3)*
     *     (3.*dnref2(i)+lambda(i)*dnref3(i))
        dis4(i)=(lambda(i)**5)*1.e4/512./(atan(1.)**3)/(c**4)*
     *     (12.*dnref2(i)+8.*lambda(i)*dnref3(i)+(lambda(i)**2)*
     *     dnref4(i))

c        write(7,90)i,lambda(i),dis2(i),dis3(i),dis4(i)
90      format(i5,4f16.6)
100     continue
        return
        end
c
c
        subroutine disprism(l1,l2,n,ref,fprism2,fprism3,fprism4)
c       *******************
        real*8 l1,l2,ref,fprism2,fprism3,lambda,c,pi,
     *     pref2,pref3,dnref1,dnref2,fprism4
        integer n
        dimension ref(0:2000),fprism2(0:2000),fprism3(0:2000),
     *     lambda(0:2000),pref2(0:2000),pref3(0:2000),
     *     dnref1(0:2000),dnref2(0:2000),fprism4(0:2000)
c
        c=0.299792458
        pi=4.*atan(1.)
c
        do 100 i=2,n-2
        lambda(i)=l1+(l2-l1)/n*i
        h=(l2-l1)/n
        dnref1(i)=(ref(i-2)-8.*ref(i-1)+8.*ref(i+1)-
     *     ref(i+2))/12./h
        dnref2(i)=(-ref(i-2)+16.*ref(i-1)-30.*ref(i)+
     *     16.*ref(i+1)-ref(i+2))/12./(h**2)
        pref2(i)=-4.*(dnref1(i)**2)
        pref3(i)=-12.*(dnref1(i)*dnref2(i)+(dnref1(i)**3)*
     *     (2.*ref(i)-1./ref(i)**3))
        fprism2(i)=(lambda(i)**3)/2./pi/(c**2)*pref2(i)*1.e4
        fprism3(i)=-(lambda(i)**4)/4./(pi**2)/(c**3)*
     *     (3.*pref2(i)+lambda(i)*pref3(i))*1.e4
100     continue
        do 110 i=3,n-3
        fprism4(i)=-(lambda(i)**2)/pi/c/h*(fprism3(i+1)-fprism3(i-1))
110	continue
        return
        end
c
c
        subroutine grating(l1,l2,n,dgrat,gamma,gdis2,gdis3,
     *     gdis4)
c       ******************
c
        real*8 l1,l2,lambda,c,pi,dgrat,gamma,gdis2,gdis3,gdis4
        integer n
        dimension lambda(0:2100),gdis2(0:2100),gdis3(0:2100),
     *    gdis4(0:2100)
c
        c=0.299792458
        pi=4.*atan(1.)
c
        do 100 i=0,n
        lambda(i)=l1+(l2-l1)/n*i
        gdis2(i)=(lambda(i)**3)/pi/(c**2)/(dgrat**2)*
     *     sqrt(1./(1.-(lambda(i)/dgrat-sin(gamma))**2)**3)*1.e4
        gdis3(i)=-gdis2(i)*1.5*lambda(i)/pi/c*
     *     (1+lambda(i)/dgrat*sin(gamma)-(sin(gamma)**2))/
     *     (1.-(lambda(i)/dgrat-sin(gamma))**2)
        gdis4(i)=
     *      -gdis3(i)*1.5*lambda(i)/pi/c*
     *         (1+lambda(i)/dgrat*sin(gamma)-(sin(gamma)**2))/
     *         (1-(lambda(i)/dgrat-sin(gamma))**2) +
     *      gdis2(i)*.75*(lambda(i)**2)/(pi**2)/(c**2)*
     *      (  (1+2.*lambda(i)/dgrat*sin(gamma)-(sin(gamma)**2))/
     *         (1-(lambda(i)/dgrat-sin(gamma))**2)+
     *        (2.*lambda(i)/dgrat)*(lambda(i)/dgrat-sin(gamma))*
     *         (1+lambda(i)/dgrat*sin(gamma)-(sin(gamma)**2))/
     *         (1-(lambda(i)/dgrat-sin(gamma))**2)**(2)  )
90      format(4f16.7)
100     continue
        return
        end
c
c
c
      SUBROUTINE powell(p,xi,n,np,ftol,iter,fret)
      INTEGER iter,n,np,NMAX,ITMAX
      REAL*8 fret,ftol,p(np),xi(np,np),func
      EXTERNAL func
      PARAMETER (NMAX=20,ITMAX=200)
CU    USES func,linmin
      INTEGER i,ibig,j
      REAL*8 del,fp,fptt,t,pt(NMAX),ptt(NMAX),xit(NMAX)
2       format(a)
      fret=func(p)
      do 11 j=1,n
        pt(j)=p(j)
11    continue
      iter=0
1     iter=iter+1
      fp=fret
      ibig=0
      del=0.
      do 13 i=1,n
        do 12 j=1,n
          xit(j)=xi(j,i)
12      continue
        fptt=fret
        call linmin(p,xit,n,fret)
        if(abs(fptt-fret).gt.del)then
          del=abs(fptt-fret)
          ibig=i
        endif
13    continue
      if(2.*abs(fp-fret).le.ftol*(abs(fp)+abs(fret)))return
      if(iter.eq.ITMAX) pause 'powell exceeding maximum iterations'
      do 14 j=1,n
        ptt(j)=2.*p(j)-pt(j)
        xit(j)=p(j)-pt(j)
        pt(j)=p(j)
14    continue
      fptt=func(ptt)
      if(fptt.ge.fp)goto 1
      t=2.*(fp-2.*fret+fptt)*(fp-fret-del)**2-del*(fp-fptt)**2
      if(t.ge.0.)goto 1
      call linmin(p,xit,n,fret)
      do 15 j=1,n
        xi(j,ibig)=xi(j,n)
        xi(j,n)=xit(j)
15    continue
      goto 1
      END
C  (C) Copr. 1986-92 Numerical Recipes Software v1]3"iA#.
c
c
c
c
      SUBROUTINE linmin(p,xi,n,fret)
      INTEGER n,NMAX
      REAL*8 fret,p(n),xi(n),TOL
      PARAMETER (NMAX=50,TOL=1.e-4)
CU    USES brent,f1dim,mnbrak
      INTEGER j,ncom
      REAL*8 ax,bx,fa,fb,fx,xmin,xx,pcom(NMAX),xicom(NMAX),brent
      COMMON /f1com/ pcom,xicom,ncom
      EXTERNAL f1dim
      ncom=n
      do 11 j=1,n
        pcom(j)=p(j)
        xicom(j)=xi(j)
11    continue
      ax=0.
      xx=1.
      call mnbrak(ax,xx,bx,fa,fx,fb,f1dim)
      fret=brent(ax,xx,bx,f1dim,TOL,xmin)
      do 12 j=1,n
        xi(j)=xmin*xi(j)
        p(j)=p(j)+xi(j)
12    continue
      return
      END
C  (C) Copr. 1986-92 Numerical Recipes Software v1]3"iA#.
c
c
c
c
      FUNCTION f1dim(x)
      INTEGER NMAX
      REAL*8 f1dim,func,x
      PARAMETER (NMAX=50)
CU    USES func
      INTEGER j,ncom
      REAL*8 pcom(NMAX),xicom(NMAX),xt(NMAX)
      COMMON /f1com/ pcom,xicom,ncom
      do 11 j=1,ncom
        xt(j)=pcom(j)+x*xicom(j)
11    continue
      f1dim=func(xt)
      return
      END
C  (C) Copr. 1986-92 Numerical Recipes Software v1]3"iA#.
c
c
c
c
      FUNCTION brent(ax,bx,cx,f,tol,xmin)
      INTEGER ITMAX
      REAL*8 brent,ax,bx,cx,tol,xmin,f,CGOLD,ZEPS
      EXTERNAL f
      PARAMETER (ITMAX=100,CGOLD=.3819660,ZEPS=1.0e-10)
      INTEGER iter
      REAL*8 a,b,d,e,etemp,fu,fv,fw,fx,p,q,r,tol1,tol2,u,v,w,x,xm
      a=min(ax,cx)
      b=max(ax,cx)
      v=bx
      w=v
      x=v
      e=0.
      fx=f(x)
      fv=fx
      fw=fx
      do 11 iter=1,ITMAX
        xm=0.5*(a+b)
        tol1=tol*abs(x)+ZEPS
        tol2=2.*tol1
        if(abs(x-xm).le.(tol2-.5*(b-a))) goto 3
        if(abs(e).gt.tol1) then
          r=(x-w)*(fx-fv)
          q=(x-v)*(fx-fw)
          p=(x-v)*q-(x-w)*r
          q=2.*(q-r)
          if(q.gt.0.) p=-p
          q=abs(q)
          etemp=e
          e=d
          if(abs(p).ge.abs(.5*q*etemp).or.p.le.q*(a-x).or.p.ge.q*(b-x)) 
     *goto 1
          d=p/q
          u=x+d
          if(u-a.lt.tol2 .or. b-u.lt.tol2) d=sign(tol1,xm-x)
          goto 2
        endif
1       if(x.ge.xm) then
          e=a-x
        else
          e=b-x
        endif
        d=CGOLD*e
2       if(abs(d).ge.tol1) then
          u=x+d
        else
          u=x+sign(tol1,d)
        endif
        fu=f(u)
        if(fu.le.fx) then
          if(u.ge.x) then
            a=x
          else
            b=x
          endif
          v=w
          fv=fw
          w=x
          fw=fx
          x=u
          fx=fu
        else
          if(u.lt.x) then
            a=u
          else
            b=u
          endif
          if(fu.le.fw .or. w.eq.x) then
            v=w
            fv=fw
            w=u
            fw=fu
          else if(fu.le.fv .or. v.eq.x .or. v.eq.w) then
            v=u
            fv=fu
          endif
        endif
11    continue
      pause 'brent exceed maximum iterations'
3     xmin=x
      brent=fx
      return
      END
C  (C) Copr. 1986-92 Numerical Recipes Software v1]3"iA#.
c
c
c
c
	      SUBROUTINE mnbrak(ax,bx,cx,fa,fb,fc,func)
      REAL*8 ax,bx,cx,fa,fb,fc,func,GOLD,GLIMIT,TINY
      EXTERNAL func
      PARAMETER (GOLD=1.618034, GLIMIT=100., TINY=1.e-20)
      REAL*8 dum,fu,q,r,u,ulim
      fa=func(ax)
      fb=func(bx)
      if(fb.gt.fa)then
        dum=ax
        ax=bx
        bx=dum
        dum=fb
        fb=fa
        fa=dum
      endif
      cx=bx+GOLD*(bx-ax)
      fc=func(cx)
1     if(fb.ge.fc)then
        r=(bx-ax)*(fb-fc)
        q=(bx-cx)*(fb-fa)
        u=bx-((bx-cx)*q-(bx-ax)*r)/(2.*sign(max(abs(q-r),TINY),q-r))
        ulim=bx+GLIMIT*(cx-bx)
        if((bx-u)*(u-cx).gt.0.)then
          fu=func(u)
          if(fu.lt.fc)then
            ax=bx
            fa=fb
            bx=u
            fb=fu
            return
          else if(fu.gt.fb)then
            cx=u
            fc=fu
            return
          endif
          u=cx+GOLD*(cx-bx)
          fu=func(u)
        else if((cx-u)*(u-ulim).gt.0.)then
          fu=func(u)
          if(fu.lt.fc)then
            bx=cx
            cx=u
            u=cx+GOLD*(cx-bx)
            fb=fc
            fc=fu
            fu=func(u)
          endif
        else if((u-ulim)*(ulim-cx).ge.0.)then
          u=ulim
          fu=func(u)
        else
          u=cx+GOLD*(cx-bx)
          fu=func(u)
        endif
        ax=bx
        bx=cx
        cx=u
        fa=fb
        fb=fc
        fc=fu
        goto 1
      endif
      return
      END
C  (C) Copr. 1986-92 Numerical Recipes Software v1]3"iA#.






c
c
c
        FUNCTION factrl(n)
        INTEGER n
        REAL factrl
CU      USES gammln
        INTEGER j,ntop
        REAL a(33),gammln
        SAVE ntop,a
        DATA ntop,a(1)/0,1./
        if (n.lt.0) then
          pause 'negative factorial in factrl'
        else if (n.le.ntop) then
          factrl=a(n+1)
        else if (n.le.32) then
          do 11 j=ntop+1,n
            a(j+1)=j*a(j)
11        continue
          ntop=n
          factrl=a(n+1)
        else
          factrl=exp(gammln(n+1.))
        endif
        return
        END
C       (C) Copr. 1986-92 Numerical Recipes Software v1]3"iA#.
c
c
c
        FUNCTION gammln(xx)
        REAL gammln,xx
        INTEGER j
        DOUBLE PRECISION ser,stp,tmp,x,y,cof(6)
        SAVE cof,stp
        DATA cof,stp/76.18009172947146d0,-86.50532032941677d0,
     *24.01409824083091d0,-1.231739572450155d0,.1208650973866179d-2,
     *-.5395239384953d-5,2.5066282746310005d0/
        x=xx
        y=x
        tmp=x+5.5d0
        tmp=(x+0.5d0)*log(tmp)-tmp
        ser=1.000000000190015d0
        do 11 j=1,6
          y=y+1.d0
          ser=ser+cof(j)/y
11      continue
        gammln=tmp+log(stp*ser/x)
        return
        END
C       (C) Copr. 1986-92 Numerical Recipes Software v1]3"iA#.
c
c
c
        subroutine refrac2(mat,omega0,omegastep,nsteps,ref)
c       ******************
        real*8 a1,a2,a3,l12,l22,l32,ref,lambda,a31,a32,
     *     a33,b31,b32,omegastep,omega0,pi,c
        integer mat,nsteps
        dimension ref(-2000:2000),lambda(-2000:2000)
c
        pi=4.*atan(1.)
        c=0.299792458
c
c       Parameters for Ti:Sapphire
c       --------------------------
c
        if(mat.ne.1)goto 10
        a1=1.023798
        a2=1.058264
        a3=5.280792
        l12=.00377588
        l22=.0122544
        l32=321.3616
10      continue
c
c       Parameters for fused silica
c       ---------------------------
c
        if(mat.ne.2)goto 11
        a1=0.6961663
        a2=0.4079426
        a3=0.8974794
        l12=.0684043**2
        l22=.1162414**2
        l32=9.896161**2
11      continue
c
c       Parameters for BK-7
c       -------------------
c
        if(mat.ne.3)goto 12
        a1=1.03961212
        a2=0.231792344
        a3=1.01046945
        l12=6.00069867e-3
        l22=2.00179144e-2
        l32=1.03560653e2
12      continue
c
        if(mat.ge.4)goto 20
        do 100 i=-nsteps,nsteps
        omega=omegastep*i
        lambda(i)=2.*pi*c/(omega+omega0)
        ref(i)=sqrt(1.+(lambda(i)**2)
     *   *(a1/(lambda(i)**2-l12)+a2/(lambda(i)**2-l22)+
     *     a3/(lambda(i)**2-l32)))
90      format(2f14.6)
100     continue
        goto 200
c
20      continue
c
c       Parameters for kdp
c       ------------------
c
        if(mat.ne.4)goto 21
        a31=1.661145
        a32=0.586015
        a33=0.691194
        b31=0.016017
        b32=30.
c
        do 101 i=-nsteps,nsteps
        omega=omegastep*i
        lambda(i)=2.*pi*c/(omega+omega0)
        ref(i)=sqrt(a31+(lambda(i)**2)*(a32/((lambda(i)**2)-b31)+
     *     a33/((lambda(i)**2)-b32)))
c        write(7,90)lambda(i),ref(i)
101     continue
        goto 200
21      continue
c
        if(mat.ne.5)goto 22
        do 102 i=-nsteps,nsteps
        omega=omegastep*i
        lambda(i)=2.*pi*c/(omega+omega0)
        ref(i)=sqrt(1.+
     *     0.8559*(lambda(i)**2)/(lambda(i)**2-(.05882**2))+
     *     0.8391*(lambda(i)**2)/(lambda(i)**2-(.141**2))+
     *     0.0009*(lambda(i)**2)/(lambda(i)**2-(.197**2))+
     *     0.6845*(lambda(i)**2)/(lambda(i)**2-(7.005**2)))
102     continue
22      continue
c
200     continue
        return
        end



