c       program pulse.for
c
        implicit real*8 (a-h,o-z)
        real*8 lambda,tnref,npass,
     *     fnref,tdis2,tdis3,tdis4,fdis2,fdis3,fdis4,
     *     fprism2,fprism3,l1,l2,knref,kdis2,kdis3,kdis4,
     *     dgstr,gamstr,gstr2,gstr3,pi,gcmp2,gcmp3,gamcmp,
     *     gstr4,bnref,bdis2,bdis3,bdis4,dgcmp,
     *     cnref,cdis2,cdis3,cdis4,gcmp4,omega,timestep,
     *     omegastep,time,psi,lstretch,lcomp,lsaff,lfused,
     *     lbk,lkdp,lcalc,c,ttnref,ffnref,bbnref,kknref,ccnref,
     *     omega0,bacmp,bastr,psi0,bacmp0,bastr0,psi01,psi02,
     *     psi03,psi04,fprism4,temp
        integer i,n,nsteps,icomment,n1,n2
        complex*16 eps,sum
	character*90 str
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
     *     sum(-2000:2000),ttnref(-2000:2000),
     *     ffnref(-2000:2000),bbnref(-2000:2000),
     *     kknref(-2000:2000),ccnref(-2000:2000),
     *     psi03(-2000:2000),psi04(-2000:2000),
     *     fprism4(0:2100),temp(-10:10)
c
        open(unit=8,file='input.dat',status='old')
	open(unit=11,file='pulse.dat',status='unknown')
        open(unit=12,file='phase.dat',status='unknown')
	open(unit=14,file='results.dat',status='old')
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
	read(14,1)str
1	format(a90)
	do 20 n=1,n2
        read(14,30)idummy,gamcmp,lcomp,
     *     psi2,psi3,psi4
30      format(i5,7f18.8)
20	continue
	gamcmp=gamcmp*pi/180.
c
        c=0.299792458
        icomment=1
c
        l1=.7900
        l2=.8100
        n=20
c
        npass=n2
c
        lsaff=2.*npass*2.
        lbk=0.5*npass*2.
        lkdp=2.*npass*2.
        lfused=0.
        lcalc=0.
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
c
        taulaser=20./1.177
        omegastep=3.e-4
        itimestep=1.
        icenter=800
        timestep=itimestep
512     format(i5,/,i5)
        nsteps=1750
        nstepst=256
        i=10
        lambda(i)=l1+(l2-l1)/n*i
        omega0=2*pi*c/lambda(i)
        call refrac2(1,omega0,omegastep,nsteps,ttnref)
        call refrac2(2,omega0,omegastep,nsteps,ffnref)
        call refrac2(3,omega0,omegastep,nsteps,bbnref)
        call refrac2(4,omega0,omegastep,nsteps,kknref)
        call refrac2(5,omega0,omegastep,nsteps,ccnref)
c
c	Calculations of phase based on actual dispersion
c	************************************************
        do 600 k=-nsteps,nsteps
        omega=omegastep*k
        bastr=asin(sin(gamstr)-2.*pi*c/(omega+omega0)/dgstr)
        bacmp=asin(sin(gamcmp)-2.*pi*c/(omega+omega0)/dgcmp)
        psi0=1.e4*lsaff/c*(ttnref(k)*(omega+omega0)-ttnref(0)*omega0)+
     *    1.e4*lfused/c*(ffnref(k)*(omega+omega0)-ffnref(0)*omega0)+
     *    1.e4*lbk/c*(bbnref(k)*(omega+omega0)-bbnref(0)*omega0)+
     *    1.e4*lkdp/c*(kknref(k)*(omega+omega0)-kknref(0)*omega0)+
     *    1.e4*lcalc/c*(ccnref(k)*(omega+omega0)-ccnref(0)*omega0)
        psi01=2.e4*lstretch*
     *       ( (omega+omega0)/c/cos(bastr)*(1+cos(bastr+gamstr))+
     *       2.*pi/dgstr*tan(bastr) )
        psi02=2.e4*lcomp*
     *       ( (omega+omega0)/c/cos(bacmp)*(1+cos(bacmp+gamcmp))+
     *       2.*pi/dgcmp*tan(bacmp))
        psi03(k)=psi0-psi01+psi02
590     format(f12.6,6f20.10)
600     continue
c
c	Calculations of phase based on Taylor expansion
c	***********************************************
        do 610 k=-nsteps,nsteps
        dummy=(psi03(1)-psi03(-1))/2./omegastep
        psi04(k)=psi03(k)-psi03(0)-dummy*k*omegastep
        omega=omegastep*k
        psi2=tdis2(i)*lsaff+fdis2(i)*lfused+bdis2(i)*lbk+
     *   kdis2(i)*lkdp+cdis2(i)*lcalc+gstr2(i)*lstretch-gcmp2(i)*lcomp
        psi3=tdis3(i)*lsaff+fdis3(i)*lfused+bdis3(i)*lbk+
     *   kdis3(i)*lkdp+cdis3(i)*lcalc+gstr3(i)*lstretch-gcmp3(i)*lcomp
        psi4=tdis4(i)*lsaff+fdis4(i)*lfused+bdis4(i)*lbk+
     *   kdis4(i)*lkdp+cdis4(i)*lcalc+gstr4(i)*lstretch-gcmp4(i)*lcomp
        psi=0.5*psi2*omega**2+(1./6.)*psi3*(omega**3)+
     *     (1./24.)*psi4*(omega**4)
        eps(k)=sqrt(pi)*taulaser*exp(-0.25*(omega*taulaser)**2)*
     *      cmplx(cos(psi04(k)),sin(psi04(k)))
        write(12,590)omega,abs(eps(k))**2,psi,psi04(k) 
610     continue
        summax=0.
        do 700 j=-nstepst,nstepst-1
        time=j*timestep
        sum(j)=0.
        do 650 k=-nsteps,nsteps
        omega=omegastep*k
        sum(j)=sum(j)+1./(2.*pi)*eps(k)*cmplx(cos(omega*time),
     *     -sin(omega*time))*omegastep
650     continue
        if(abs(sum(j)).gt.summax)summax=abs(sum(j))
700     continue
        ifullmin=-nstepst
        ifullmax=-ifullmin
        do 710 j=-nstepst,nstepst-1
        time=j*timestep
        write(11,590)time,(abs(sum(j))/summax)**2
591     format(f12.6,f20.10,i5,6f20.10)
        if((abs(sum(j))/summax)**2.gt.(0.5).and.
     *      (abs(sum(j-1))/summax)**2.lt.(0.5).
     *      and.ifullmin.eq.-nstepst)ifullmin=j-1
        if((abs(sum(j))/summax)**2.lt.(0.5).and.
     *      (abs(sum(j-1))/summax)**2.gt.(0.5))ifullmax=j
710     continue

711     format(3f16.8,2i7)
1000    continue
        temp(jj)=(ifullmax-ifullmin)*timestep
1090    continue
c        write(12,1095) (temp(jj),jj=-10,10,1)
1095    format(21f16.8)
1100    continue
c
        stop ' '
        end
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
c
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
110     continue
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
c        write(11,90)lambda(i),gdis2(i),gdis3(i),gdis4(i)
90      format(4f16.7)
100     continue
        return
        end
