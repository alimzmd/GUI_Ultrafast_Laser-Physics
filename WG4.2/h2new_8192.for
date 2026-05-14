c	program h2new_2.for
c
	parameter(nsize1=8192,nsize2=16384,nft=400)
	real*8 vg,vu,vx,dt,finaltime,dx,xmin,r,xmax,field,om,phi,cycles,
     *     delay,beta,mured,energy,etacap,dtdelay,t,vlaser,field0,
     *     sumtot,psigmomtot,psiumomtot,psigft,sumft,ep,rp
	real datafour
	complex*16 aband1,aband1l,d,bb1,v,psi,imag,psirelax,
     *     psi2,sum,psig,psiu,psigmom,psiumom,psigfour
	integer option,ndelays,ivselect,iprint,ncep,ndt
	character*1 cnvar1
	character*2 cnvar2
	dimension vg(1:nsize1),vu(1:nsize1),vx(1:nsize1),r(1:nsize1),
     *     aband1(1:2*nsize1,1:5),aband1l(1:2*nsize1,1:2),
     *     indx1(1:2*nsize1),bb1(1:2*nsize1),v(1:2*nsize1),
     *     psi(1:2*nsize1),psirelax(1:nsize1,0:15),psi2(1:nsize1),
     *     psig(1:nsize1),psiu(1:nsize1),psigmom(1:nsize1),
     *     psiumom(1:nsize1),sumtot(1:5000),
     *     psigmomtot(1:nsize1/2,1:5000),
     *     psiumomtot(1:nsize1/2,1:5000),psigft(1:nft,1:nsize2),
     *     psigfour(1:nsize2),datafour(1:2*nsize2),sumft(1:nsize2)
c
	open(unit=4,file='input.dat',status='old')
	open(unit=5,file='potentials.dat',status='unknown')
	open(unit=8,file='relaxation.dat',status='unknown')
	open(unit=9,file='wavefunction-start.dat',status='unknown')
c	open(unit=10,file='psig.dat',status='unknown')
c	open(unit=11,file='psiu.dat',status='unknown')
c	open(unit=12,file='psigmom.dat',status='unknown')
c       open(unit=13,file='psiumom.dat',status='unknown')
	open(unit=15,file='laserfield.dat',status='unknown')
	open(unit=16,file='psigmom_final.dat',status='unknown')
	open(unit=17,file='psiumom_final.dat',status='unknown')
	open(unit=18,file='sumtot.dat',status='unknown')
	open(unit=19,file='vibrational_states.dat',status='unknown')
	open(unit=20,file='psigmom_matrix.dat',status='unknown')
	open(unit=21,file='psiumom_matrix.dat',status='unknown')
	open(unit=22,file='asymmetry.dat',status='unknown')
	open(unit=23,file='psigfourft.dat',status='unknown')
	open(unit=24,file='psigfour.dat',status='unknown')
	open(unit=25,file='sumft.dat',status='unknown')
	open(unit=26,file='eigenvalues.dat',status='unknown')
c
	option=1
	read(4,*)option
	write(6,*)'option',option
        pi=4.*atan(1.)
	imag=cmplx(0.,1.)
        mured=918.076
	read(4,*)dt
	read(4,*)dx
c
	do 10 nx=1,nsize1
	r(nx)=nx*dx
10	continue
	xmin=r(1)
        xmax=r(nsize1)
	mured=915.
	etacap=1.e-3
c	
c	input laser parameters
c	**********************
	read(4,*)field
	read(4,*)om
	read(4,*)phi
	read(4,*)cycles
	read(4,*)delay
	read(4,*)nrelax
	read(4,*)nprop
	read(4,*)nfields
	read(4,*)ndelays
	read(4,*)ncep
	read(4,*)dtdelay
	read(4,*)ivselect
	read(4,*)iprint
c
	write(6,*)dt,dx
	write(6,*)field,om,phi,cycles,delay
c
	call potentials(vg,vu,dx)
	do 20 i=1,nsize1
	write(5,21)r(i),vg(i),vu(i)
	v(2*i-1)=vg(i)
	if(i.ge.nsize1-200)
     *    v(2*i-1)=v(2*i-1)-imag*etacap*(r(i)-(nsize1-200)*dx)**2
	v(2*i)=vu(i)
	if(i.ge.nsize1-200)
     *    v(2*i)=v(2*i)-imag*etacap*(r(i)-(nsize1-200)*dx)**2
20	continue
21	format(4e14.5)
c
c
c==============================================================================
c	start relaxation
c==============================================================================
c
	beta=dt/2./mured/(dx**2)
	if(option.eq.2)goto 217
	do 212 iv=0,ivselect
c
	do 50 i=1,nsize1
	psi(2*i-1)=exp(-0.1*(r(i)-3.)**2)
	psi(2*i)=0.
50	continue
c
	do 200 iloop=1,nrelax
	if(1000*(iloop/1000).eq.iloop)write(6,*)iloop
c
	do 150 i=1,2*nsize1
	do 149 j=1,5
	aband1(i,j)=0.
149	continue
150	continue
c
	do 160 i=1,2*nsize1
	aband1(i,1)=-0.5*beta
	aband1(i,3)=1.+beta+dt*v(i)/2.
	aband1(i,5)=-0.5*beta
	if(i.ge.3.and.i.le.2*nsize1-2)
     *     bb1(i)=
     *     0.5*beta*psi(i+2)+
     *     (1.-beta-dt*v(i)/2.)*psi(i)+
     *     0.5*beta*psi(i-2)
160	continue
	bb1(1)=0.5*beta*psi(3)+(1.-beta-dt*v(1)/2.)*psi(1)
	bb1(2)=0.5*beta*psi(4)+(1.-beta-dt*v(2)/2.)*psi(2)
	bb1(2*nsize1-1)=
     *     (1.-beta-dt*v(2*nsize1-1)/2.)*psi(2*nsize1-1)+
     *     0.5*beta*psi(2*nsize1-3)
	bb1(2*nsize1)=
     *     (1.-beta-dt*v(2*nsize1)/2.)*psi(2*nsize1)+
     *     0.5*beta*psi(2*nsize1-2)
	call bandec(aband1,2*nsize1,2,2,2*nsize1,5,aband1l,
     *     2,indx1,d)
	call banbks(aband1,2*nsize1,2,2,2*nsize1,5,aband1l,
     *     2,indx1,bb1)
c
	do 170 i=1,2*nsize1
	psi(i)=bb1(i)
170	continue
	if(iv.eq.0)goto 190
	do 180 ivv=0,iv-1
	sum=0.
	do 175 i=1,nsize1
	sum=sum+psi(2*i-1)*psirelax(i,ivv)*dx
175	continue
	do 176 i=1,nsize1
	psi(2*i-1)=psi(2*i-1)-sum*psirelax(i,ivv)
176	continue
180	continue
190	continue
	call rnormpos1d(psi,nsize1,dx)
	call energy1d(psi,nsize1,dx,mured,v,energy)
c	write(6,*)energy
	if(100*(iloop/100).eq.iloop)write(8,*)iloop,energy
200	continue
c
	do 210 i=1,nsize1
	write(9,*)r(i),abs(psi(2*i-1))**2,abs(psi(2*i))**2
210	continue
c
	do 211 i=1,nsize1
	psirelax(i,iv)=psi(2*i-1)
211	continue
	write(6,*)energy
	write(26,215)iv,energy
212	continue
215	format(i5,f12.8)
c
	do 213 i=1,nsize1
	write(19,214)r(i),(psirelax(i,iv),iv=0,10)
213	continue
214	format(30e14.5)
217	continue
c
c==============================================================================
c	Propagation
c==============================================================================
c
	call cpu_time(result)
	write(6,*)'start propagation - time=',result
	alphalaser=2.*log(2.)/(cycles**2)*(om**2)/(4.*(pi**2))
	write(6,*)alphalaser
c
	if(option.eq.1)nvar=nfields
	if(option.eq.2)nvar=ndelays
	if(option.eq.3)nvar=ncep
	do 400 ivar=1,nvar
	if(ivar.le.9)write(cnvar1,'(i1)')ivar
	if(ivar.ge.10)write(cnvar2,'(i2)')ivar
	if(ivar.le.9.and.iprint.eq.1)
     *	open(unit=10,file='psig'//cnvar1//'.dat',status='unknown')
	if(ivar.le.9.and.iprint.eq.1)
     *	open(unit=14,file='psigproj'//cnvar1//'.dat',status='unknown')
	if(ivar.le.9.and.iprint.eq.1)
     *  open(unit=11,file='psiu'//cnvar1//'.dat',status='unknown')
	if(ivar.le.9.and.iprint.eq.1)
     *  open(unit=12,file='psigmom'//cnvar1//'.dat',status='unknown')
        if(ivar.le.9.and.iprint.eq.1)
     *  open(unit=13,file='psiumom'//cnvar1//'.dat',status='unknown')
	if(ivar.ge.10.and.iprint.eq.1)
     *	open(unit=10,file='psig'//cnvar2//'.dat',status='unknown')
	if(ivar.ge.10.and.iprint.eq.1)
     *	open(unit=14,file='psigproj'//cnvar2//'.dat',status='unknown')
	if(ivar.ge.10.and.iprint.eq.1)
     *  open(unit=11,file='psiu'//cnvar2//'.dat',status='unknown')
	if(ivar.ge.10.and.iprint.eq.1)
     *  open(unit=12,file='psigmom'//cnvar2//'.dat',status='unknown')
        if(ivar.ge.10.and.iprint.eq.1)
     *  open(unit=13,file='psiumom'//cnvar2//'.dat',status='unknown')
	if(option.ne.1)goto 220
	field0=field*ivar
	delay0=delay
	cep0=0.
	write(6,*)'field0',field0,'   delay0',delay0,
     *     '   cep0',cep0
	do 218 i=1,nsize1
	psi(2*i-1)=psirelax(i,ivselect)
	psi(2*i)=0.
	ndt=0
218	continue
	goto 245
220	continue
	if(option.ne.2)goto 230
	field0=field
	delay0=delay+ivar*dtdelay
	cep0=0.
	write(6,*)'field0',field0,'   delay0',delay0,
     *     '   cep0',cep0
	do 225 i=1,nsize1
	psi(2*i-1)=exp(-10.*(r(i)-1.5)**2)
	psi(2*i)=0.
225	continue
	ndt=ivar*dtdelay/dt
	call rnormpos1d(psi,nsize1,dx)
	goto 245
230	continue
	if(option.ne.3)goto 240
	field0=field
	delay0=delay
	if(nvar.eq.1)cep0=0.
	if(nvar.ne.0)cep0=(ivar-1)*2.*pi/(nvar-1.)
	write(6,*)'field0',field0,'   delay0',delay0,
     *     '   cep0',cep0
	do 238 i=1,nsize1
c	psi(2*i-1)=psirelax(i,ivselect)
	psi(2*i-1)=0.
	psi(2*i)=exp(-10.*(r(i)-1.5)**2)
238	continue
	ndt=0



240	continue
245	continue
c
	do 300 iloop=1,nprop+ndt
	if(10000*(iloop/10000).eq.iloop)write(6,*)iloop
	t=iloop*dt
	vlaser=field0*cos(om*(t-delay0)+cep0)*
     *     exp(-alphalaser*((t-delay0)**2))
	if(10*(iloop/10).eq.iloop)write(15,*)t,vlaser
c
	do 250 i=1,2*nsize1
	do 249 j=1,5
	aband1(i,j)=0.
249	continue
250	continue
c
	do 260 i=1,2*nsize1
	ii=i/2
	if(2*(i/2).ne.i)ii=ii+1
	bb1(i)=0.
	aband1(i,3)=1.+imag*beta+imag*dt*v(i)/2.
	aband1(i,1)=-0.5*imag*beta
	aband1(i,5)=-0.5*imag*beta
	if(2*(i/2).ne.i)aband1(i,4)=0.5*imag*dt*vlaser*r(ii)
	if(2*(i/2).eq.i)aband1(i,2)=0.5*imag*dt*vlaser*r(ii)
	if(i.ge.3.and.i.le.2*nsize1-2.and.2*(i/2).ne.i)bb1(i)=
     *     0.5*imag*beta*psi(i+2)+
     *     (1.-imag*beta-imag*dt*v(i)/2.)*psi(i)+
     *     0.5*imag*beta*psi(i-2)
     *     -imag*dt*vlaser*r(ii)/2.*psi(i+1)
	if(i.ge.3.and.i.le.2*nsize1-2.and.2*(i/2).eq.i)bb1(i)=
     *     0.5*imag*beta*psi(i+2)+
     *     (1.-imag*beta-imag*dt*v(i)/2.)*psi(i)+
     *     0.5*imag*beta*psi(i-2)
     *     -imag*dt*vlaser*r(ii)/2.*psi(i-1)
	bb1(1)=0.5*imag*beta*psi(3)+
     *     (1.-imag*beta-imag*dt*v(1)/2.)*psi(1)
     *     -imag*dt*vlaser*r(1)/2.*psi(2)
	bb1(2)=0.5*imag*beta*psi(4)+
     *     (1.-imag*beta-imag*dt*v(2)/2.)*psi(2)
     *     -imag*dt*vlaser*r(1)/2.*psi(1)
	bb1(2*nsize1-1)=(1.-imag*beta-
     *     imag*dt*v(2*nsize1-1)/2.)*psi(2*nsize1-1)+
     *     0.5*imag*beta*psi(2*nsize1-3)
     *     -imag*dt*vlaser*r(nsize1)/2.*psi(2*nsize1)
	bb1(2*nsize1)=(1.-imag*beta-
     *     imag*dt*v(2*nsize1)/2.)*psi(2*nsize1)+
     *     0.5*imag*beta*psi(2*nsize1-2)
     *     -imag*dt*vlaser*r(nsize1)/2.*psi(2*nsize1-1)
260	continue
	call bandec(aband1,2*nsize1,2,2,2*nsize1,5,aband1l,2,
     *     indx1,d)
	call banbks(aband1,2*nsize1,2,2,2*nsize1,5,aband1l,2,
     *     indx1,bb1)
c
	do 270 i=1,2*nsize1
	psi(i)=bb1(i)
270	continue
c
c	project out ground state
c	========================
c
	if(100*(iloop/100).ne.iloop)goto 299
	sum=0.
	do 275 i=1,nsize1
	sum=sum+psi(2*i-1)*psirelax(i,0)*dx
275	continue
	do 276 i=1,nsize1
	psi2(i)=psi(2*i-1)-sum*psirelax(i,0)
276	continue
	if(option.eq.1.and.iprint.eq.1)
     *     write(10,280)(abs(psi(2*i-1))**2,i=1,nsize1)
	if(option.eq.1.and.iprint.eq.1)
     *     write(14,280)(abs(psi2(i))**2,i=1,nsize1)
	if(option.eq.2.and.iprint.eq.1)
     *     write(10,280)(abs(psi(2*i-1))**2,i=1,nsize1)
	if(iprint.eq.1)write(11,280)(abs(psi(2*i))**2,i=1,nsize1)
	do 279 ii=1,nft
	psigft(ii,iloop/100)=abs(psi(2*ii-1))**2
279	continue
280	format(20000e14.5)
c
	do 285 i=1,nsize1
	psig(i)=psi(2*i-1)
	psiu(i)=psi(2*i)
285	continue
	call postomom4(psig,psigmom,nsize1,iflag)
	call postomom4(psiu,psiumom,nsize1,iflag)
	if(iprint.eq.1)write(12,280)(abs(psigmom(i))**2,i=1,nsize1/2)
	if(iprint.eq.1)write(13,280)(abs(psiumom(i))**2,i=1,nsize1/2)
c
299 	continue
300	continue
	a=abs(psigmom(i)-psiumom(i))**2
	write(20,280)(abs(psigmom(i))**2,i=1,nsize1/2)
	write(21,280)(abs(psiumom(i))**2,i=1,nsize1/2)
	if(option.eq.3)
     *  write(22,280)((abs(psigmom(i)+psiumom(i))**2-
     *                 abs(psigmom(i)-psiumom(i))**2)/(
     *                 abs(psigmom(i)+psiumom(i))**2+
     *                 abs(psigmom(i)-psiumom(i))**2),i=1,nsize1/2)
	do 310 i=1,nsize1/2
c	write(16,*)i*2.*pi/nsize1/dx,abs(psigmom(i))**2,
c     *     abs(psiumom(i))**2
	psigmomtot(i,ivar)=abs(psigmom(i))**2
	psiumomtot(i,ivar)=abs(psiumom(i))**2
310	continue
	sumtot(ivar)=0.
	do 311 i=1,nsize1/2
	sumtot(ivar)=sumtot(ivar)+abs(psiumom(i))**2
311	continue
	write(6,*)field,sum
400	continue
c
	do 500 i=1,nsize1/2
	write(16,501)i*2.*pi/nsize1/dx,(psigmomtot(i,ivar),
     *     ivar=1,nvar)
	write(17,501)i*2.*pi/nsize1/dx,(psiumomtot(i,ivar),
     *     ivar=1,nvar)
500	continue
501	format(100e14.5)
	do 502 ivar=1,nvar
	write(18,*)ivar*field,sumtot(ivar)
502	continue
c
	if(option.ne.2)goto 600
c
	do 505 i=1,nsize2
	sumft(i)=0.
505	continue
c
	do 550 j=1,nft
	write(24,551)(psigft(j,i),i=1,nprop/100)
	do 510 i=1,nsize2
	psigfour(i)=0.
510	continue
	do 520 i=1,nprop/100
	psigfour(i)=psigft(j,i)
520	continue	
        do 530 i=1,nsize2
        datafour(2*i-1)=dreal(psigfour(i))
        datafour(2*i)=dimag(psigfour(i))
530     continue
        call four1(datafour,nsize2,-1)
        do 540 i=1,nsize2
        psigfour(i)=cmplx(datafour(2*i-1),datafour(2*i))
	sumft(i)=sumft(i)+abs(psigfour(i))**2
540     continue
	write(23,551)(abs(psigfour(i))**2,i=1,nsize2/2)
550	continue
551	format(10000e14.5)
c
	do 560 i=1,nsize2/2
	rp=(i-1)*pi/(100*dt)/nsize2*2
	write(25,551)rp,sumft(i)
560	continue
600	continue
c
	call cpu_time(result)
	write(6,*)'klaar - time=',result
	stop
	end
c
c	===================================================================
c
	subroutine potentials(vg,vu,dx)
	real*8 vg,vu,dx,a1,a2,a3,a4,a5,a6,a7,b3,b4,b5,r,deltae,e0,
     *     alpha1,alpha2,alpha3,alpha4
	parameter(nsize1=8192)
	dimension vg(1:nsize1),vu(1:nsize1)
c
	do 500 i=1,nsize1
	r=i*dx
c
	a1=446.5741
	a2=905.1538
	a3=223.2718
	a4=307.0596
	a5=-235.4166
	a6=214.0609
	a7=-52.89581
	b3=38.57209
	b4=-38.28025
	b5=31.65441
	alpha1=(a1-3*exp(1.))/3./exp(1.)
	alpha2=(-a1+a2+209.*exp(1.)/30.)/3./exp(1.)
	alpha3=(a7-4.)/8.
	deltae=exp(-r-1.)*
     *      (3.*exp(1.)+a1*r+a2*(r**2)+a3*(r**3)+a4*(r**4)
     *         +a5*(r**5)+a6*(r**6)+a7*(r**7)+8*(r**8))/
     *      (1.+alpha1*r+alpha2*(r**2)+b3*(r**3)+b4*(r**4)
     *         +b5*(r**5)+alpha3*(r**6)+r**7)
c
	a1=267.095
	a2=375.335
	a3=-180.965
	a4=60.700
	b3=124.971
	b4=-57.4398
	b5=10.5173
	alpha1=(a1+1.5)/2.
	alpha2=(6.*a1+8.*a2+9.)/16.
	alpha3=2.*(a3+30.)/9.
	alpha4=2*a4/9.
	e0=(2.+a1*r+a2*(r**2)+a3*(r**3)+a4*(r**4)-9*(r**5))/r/
     *      (1.+alpha1*r+alpha2*(r**2)+b3*(r**3)+b4*(r**4)+
     *      b5*(r**5)-alpha3*(r**6)-alpha4*(r**7)+2.*(r**8))
c
	vg(i)=0.5*(e0-0.5*deltae)
	vu(i)=0.5*(e0+0.5*deltae)
c
500	continue
	return
	end
c
c	===================================================================
c
	subroutine rnormpos1d(psi,nmax,dr)
	real*8 dr,sum
	complex*16 psi
	dimension psi(1:2*nmax)
c
	sum=0.
	do 100 i=1,2*nmax
	sum=sum+dr*(abs(psi(i))**2)
100	continue
	do 110 i=1,2*nmax
	psi(i)=psi(i)/sqrt(sum)
110	continue
	return
	end
c
c	=================================================================*
c
	subroutine energy1d(psi,nmax,dr,mured,v,e)
	real*8 dr,mured,e
	integer nmax
	complex*16 psi,cc,v,etemp
	dimension psi(1:2*nmax),v(1:2*nmax)
c
	etemp=0.
	do 100 i=2,nmax-1
	etemp=etemp+
     *   -cc(psi(2*i-1))*
     *   (psi(2*i+1)-2.*psi(2*i-1)+psi(2*i-3))/2./mured/(dr**2)
     *   +v(2*i-1)*abs(psi(2*i-1))**2
100	continue
	e=etemp*dr
	return	
	end
c
c	===================================================================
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
c	===================================================================
c
      SUBROUTINE bandec(a,n,m1,m2,np,mp,al,mpl,indx,d)
      INTEGER m1,m2,mp,mpl,n,np,indx(n)
      complex*16 d
      complex*16 a(np,mp),al(np,mpl),TINY
      PARAMETER (TINY=1.e-20)
      INTEGER i,j,k,l,mm
      complex*16 dum
      mm=m1+m2+1
c	write(6,*)mm,mp,m1,mpl,n,np
      if(mm.gt.mp.or.m1.gt.mpl.or.n.gt.np) pause 'bad args in bandec'
      l=m1
      do 13 i=1,m1
        do 11 j=m1+2-i,mm
          a(i,j-l)=a(i,j)
11      continue
        l=l-1
        do 12 j=mm-l,mm
          a(i,j)=0.
12      continue
13    continue
      d=1.
      l=m1
      do 18 k=1,n
        dum=a(k,1)
        i=k
        if(l.lt.n)l=l+1
        do 14 j=k+1,l
          if(abs(a(j,1)).gt.abs(dum))then
            dum=a(j,1)
            i=j
          endif
14      continue
        indx(k)=i
        if(dum.eq.0.) a(k,1)=TINY
        if(i.ne.k)then
          d=-d
          do 15 j=1,mm
            dum=a(k,j)
            a(k,j)=a(i,j)
            a(i,j)=dum
15        continue
        endif
        do 17 i=k+1,l
          dum=a(i,1)/a(k,1)
          al(k,i-k)=dum
          do 16 j=2,mm
            a(i,j-1)=a(i,j)-dum*a(k,j)
16        continue
          a(i,mm)=0.
17      continue
18    continue
      return
      END
C  (C) Copr. 1986-92 Numerical Recipes Software v1]3"iA#.c
c
c==============================================================================
c
      SUBROUTINE banbks(a,n,m1,m2,np,mp,al,mpl,indx,b)
      INTEGER m1,m2,mp,mpl,n,np,indx(n)
      complex*16 a(np,mp),al(np,mpl),b(n)
      INTEGER i,k,l,mm
      complex*16 dum
      mm=m1+m2+1
      if(mm.gt.mp.or.m1.gt.mpl.or.n.gt.np) pause 'bad args in banbks'
      l=m1
      do 12 k=1,n
        i=indx(k)
        if(i.ne.k)then
          dum=b(k)
          b(k)=b(i)
          b(i)=dum
        endif
        if(l.lt.n)l=l+1
        do 11 i=k+1,l
          b(i)=b(i)-al(k,i-k)*b(k)
11      continue
12    continue
      l=1
      do 14 i=n,1,-1
        dum=b(i)
        do 13 k=2,l
          dum=dum-a(i,k)*b(k+i-1)
13      continue
        b(i)=dum/a(i,1)
        if(l.lt.mm) l=l+1
14    continue
      return
      END
C  (C) Copr. 1986-92 Numerical Recipes Software v1]3"iA#.
c
c==============================================================================
c
        subroutine postomom4(psig,psigmom,nxmax,iflag)
        real*4 data4
        real*8 data8,rnxmax
        integer iflag
        complex*16 psig,psigmom
        dimension psig(1:nxmax),data4(1:2*nxmax),data8(1:2*nxmax),
     *     psigmom(1:nxmax)
        rnxmax=nxmax
        do 700 i=1,nxmax
        data4(2*i-1)=dreal(psig(i))
        data4(2*i)=dimag(psig(i))
700     continue
        call four1(data4,nxmax,-1)
        do 800 i=1,nxmax
        psigmom(i)=cmplx(data4(2*i-1),data4(2*i))
800     continue
        return
        end
c
c===============================================================================
c
        SUBROUTINE four1(data,nn,isign)
        INTEGER isign,nn
        REAL data(2*nn)
        INTEGER i,istep,j,m,mmax,n
        REAL tempi,tempr
        DOUBLE PRECISION theta,wi,wpi,wpr,wr,wtemp
        n=2*nn
        j=1
        do 11 i=1,n,2
          if(j.gt.i)then
            tempr=data(j)
            tempi=data(j+1)
            data(j)=data(i)
            data(j+1)=data(i+1)
            data(i)=tempr
            data(i+1)=tempi
          endif
          m=n/2
1         if ((m.ge.2).and.(j.gt.m)) then
            j=j-m
            m=m/2
          goto 1
          endif
          j=j+m
11      continue
        mmax=2
2       if (n.gt.mmax) then
          istep=2*mmax
          theta=6.28318530717959d0/(isign*mmax)
          wpr=-2.d0*sin(0.5d0*theta)**2
          wpi=sin(theta)
          wr=1.d0
          wi=0.d0
          do 13 m=1,mmax,2
            do 12 i=m,n,istep
              j=i+mmax
              tempr=sngl(wr)*data(j)-sngl(wi)*data(j+1)
              tempi=sngl(wr)*data(j+1)+sngl(wi)*data(j)
              data(j)=data(i)-tempr
              data(j+1)=data(i+1)-tempi
              data(i)=data(i)+tempr
              data(i+1)=data(i+1)+tempi
12          continue
            wtemp=wr
            wr=wr*wpr-wi*wpi+wr
            wi=wi*wpr+wtemp*wpi+wi
13        continue
          mmax=istep
        goto 2
        endif
        return
        END
C       (C) Copr. 1986-92 Numerical Recipes Software v1]3"iA#.
c

