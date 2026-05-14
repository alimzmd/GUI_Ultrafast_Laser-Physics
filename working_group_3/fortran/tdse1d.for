c	program tdse1d_2025.for
c	=======================
c
	parameter (nsize1=8192)
	real*8 x,dx,dt,asoft,xcap,etacap,murede,energy,
     *     betae,time,omega,field,delay,peakfield
	complex*16 vne,psi,imag,acn1,bcn1,ccn1,rcn1,ucn1
	integer i,iloopmax,irelax,ncycles
	dimension vne(-nsize1:nsize1-1),
     *      psi(-nsize1:nsize1-1),acn1(1:2*nsize1),
     *      bcn1(1:2*nsize1),ccn1(1:2*nsize1),rcn1(1:2*nsize1),
     *      ucn1(1:2*nsize1)
	common / omegalaser / peakfield,omega,delay,ncycles
	open(unit=7,file='energy.dat',status='unknown')
	open(unit=8,file='wavefunction.dat',status='unknown')
	open(unit=9,file='laser.dat',status='unknown')
	open(unit=10,file='input.dat',status='old')
c
	call cpu_time(result)
	write(6,*)'elapsed time',result
	imag=cmplx(0.,1.)
	read(10,*)dx
	read(10,*)dt
	read(10,*)xcap
	read(10,*)etacap
	read(10,*)asoft
	murede=1.
	betae=dt/2./murede/(dx**2)
	read(10,*)irelax
	read(10,*)iloopmax
	read(10,*)ncycles
	read(10,*)omega
	read(10,*)peakfield
	read(10,*)delay

c
	do 10 i=-nsize1,nsize1-1
	x=i*dx
	vne(i)=-1./sqrt(x**2+asoft)
	if(x.le.-xcap)vne(i)=vne(i)-imag*etacap*(x+xcap)**2
	if(x.ge.xcap)vne(i)=vne(i)-imag*etacap*(x-xcap)**2
	psi(i)=exp(-0.001*(x**2))
10	continue
c
	call rnormpos1d(psi,nsize1,dx)
	call energy1d(psi,nsize1,dx,murede,vne,energy)
	write(6,*)'energy=',energy
c
c	---------------------------------------------------------
c	start relaxation
c	---------------------------------------------------------
c
	do 50 m=1,irelax
	do 25 i=-nsize1,nsize1-1
	acn1(i+nsize1+1)=-0.5*betae
	ccn1(i+nsize1+1)=-0.5*betae
	bcn1(i+nsize1+1)=1.+betae+0.5*vne(i)*dt
	if(i.gt.-nsize1.and.i.lt.nsize1-1)
     *     rcn1(i+nsize1+1)=0.5*betae*psi(i+1)+
     *    (1.-betae-0.5*vne(i)*dt)*psi(i)+0.5*betae*psi(i-1)
	if(i.eq.-nsize1)
     *     rcn1(i+nsize1+1)=0.5*betae*psi(i+1)+
     *    (1.-betae-0.5*vne(i)*dt)*psi(i)
	if(i.eq.nsize1-1)
     *     rcn1(i+nsize1+1)=
     *    (1.-betae-0.5*vne(i)*dt)*psi(i)+0.5*betae*psi(i-1)
25	continue
        call tridiag(acn1,bcn1,ccn1,rcn1,ucn1,2*nsize1)
	do 26 i=-nsize1,nsize1-1
	psi(i)=ucn1(i+nsize1+1)
26	continue
30	continue
	call rnormpos1d(psi,nsize1,dx)
	call energy1d(psi,nsize1,dx,murede,vne,energy)
	if(1000*(m/1000).eq.m)write(6,31)'iteratie=',m,'energy=',energy
	write(7,32)m*dt,energy
31	format(a9,i8,a9,f20.14)
32	format(f10.3,f20.14)
c
50	continue
c	---------------------------------------------------------------
c	end of relaxation, start propagation
c	---------------------------------------------------------------
c
	do 100 m=1,iloopmax
	time=m*dt
	field=0.
	call laser(time,field)
	write(9,*)time,field
c
	do 60 i=-nsize1,nsize1-1
	acn1(i+nsize1+1)=-0.5*imag*betae
	ccn1(i+nsize1+1)=-0.5*imag*betae
	bcn1(i+nsize1+1)=1.+imag*betae+0.5*imag*(vne(i)+field*i*dx)*dt
	if(i.gt.-nsize1.and.i.lt.nsize1-1)
     *     rcn1(i+nsize1+1)=0.5*imag*betae*psi(i+1)+
     *    (1.-imag*betae-0.5*imag*(vne(i)+field*i*dx)*dt)*psi(i)
     *     +0.5*imag*betae*psi(i-1)
	if(i.eq.-nsize1)
     *     rcn1(i+nsize1+1)=0.5*imag*betae*psi(i+1)+
     *    (1.-imag*betae-0.5*imag*(vne(i)+field*i*dx)*dt)*psi(i)
	if(i.eq.nsize1-1)
     *     rcn1(i+nsize1+1)=
     *    (1.-imag*betae-0.5*imag*(vne(i)+field*i*dx)*dt)*psi(i)
     *     +0.5*imag*betae*psi(i-1)
60	continue
        call tridiag(acn1,bcn1,ccn1,rcn1,ucn1,2*nsize1)
	do 70 i=-nsize1,nsize1-1
	psi(i)=ucn1(i+nsize1+1)
70	continue
	if(1000*(m/1000).eq.m)write(6,31)'iteratie=',m
	if(100*(m/100).eq.m)write(8,101)
     *     (abs(psi(i))**2,i=-nsize1,nsize1-1,4)
100 	continue
101	format(10000e14.5)
c
c	do 260 i=-nsize1,nsize1-1
c	psi_electron(i)=abs(psi(i))**2
c259	continue
c	if(psi_electron(i).le.(1.e-30))psi_electron(j)=1.e-30
c260	continue
299	continue
300	continue
301	format(3e16.7)

	call cpu_time(result)
	write(6,*)'elapsed time',result

	stop
	end
c
c	=========================================================
c
	subroutine rnormpos1d(psi,nsize1,dx)
	real*8 dx,sum
	complex*16 psi
	dimension psi(-nsize1:nsize1-1)
c
	sum=0.
	do 100 i=-nsize1,nsize1-1
	sum=sum+dx*(abs(psi(i))**2)
100	continue
	do 110 i=-nsize1,nsize1-1
	psi(i)=psi(i)/sqrt(sum)
110	continue
c
	return
	end
c
c	=========================================================
c
	subroutine energy1d(psi,nsize1,dx,murede,vne,e)
	real*8 dx,murede,e
	integer nsize1
	complex*16 psi,etemp,cc,vne
	dimension psi(-nsize1:nsize1-1),
     *     vne(-nsize1:nsize1-1)
c
	etemp=0.
	do 100 i=-nsize1+1,nsize1-2
	etemp=etemp
     *     -cc(psi(i))*(psi(i+1)-2.*psi(i)+psi(i-1))/2./
     *     murede/(dx**2)
     *     +vne(i)*abs(psi(i))**2
100	continue
	e=etemp*dx
	return	
	end
c
c	=========================================================
c
	function cc(a)
	complex*16 a,cc
	real*8 b,c
	b=dreal(a)
	c=dimag(a)
	cc=cmplx(b,-c)
	return
	end
c
c	=========================================================
c
        subroutine tridiag(a,b,c,r,u,n)
        integer n,nmax
        complex*16 a(n),b(n),c(n),r(n),u(n)
        parameter(nmax=131072)
        integer j
        complex*16 bet,gam(nmax)
c
        if(b(1).eq.0.)pause 'tridiag: rewrite equations'
        bet=b(1)
        u(1)=r(1)/bet
        do 100 j=2,n
        gam(j)=c(j-1)/bet
        bet=b(j)-a(j)*gam(j)
        if(bet.eq.0.)pause 'tridiag failed'
        u(j)=(r(j)-a(j)*u(j-1))/bet
100     continue
        do 200 j=n-1,1,-1
        u(j)=u(j)-gam(j+1)*u(j+1)
200     continue
        return
        end
c
c	=========================================================
c
	subroutine laser(time,field)
	real*8 time,field,pi,omega,delay,peakfield
        integer ncycles
	common / omegalaser / peakfield,omega,delay,ncycles
c
	pi=4.*atan(1.)
	field=0.
	if(time.ge.delay.and.time.le.(2.*ncycles*pi/omega)+delay)
     *	field=peakfield*(sin(omega*(time-delay)/2./ncycles)**2)*
     *          cos(omega*(time-delay))
	return
	end

