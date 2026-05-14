c       program comtraj2.for
        implicit real*8(a-h,o-z)
c
        real*8 omega,time,pi,arg,period,pulse,pz,pr,ip,b1,b2,
     *     ncycles,xstor,zstor,pxstor,pzstor,tstor,pr2,yold,dummy2,
     *     dummy3,field
	real xr1,xr2,pstep
        complex*16 at,atsq,atsqint,gt,icom,z1,tsp1,tsp,tsp2,s1,s2,et,
     *     atsqint2,gt2,dummy,s,tspre,pic
        integer icnt,icross,i1,i2,i3,i4,icross1,icross2,i0,j0,
     *     ncount1,ncount2,idum
        dimension pic(-6000:6000,-2000:2000)
        common / momenta / pz,pr,omega,ncycles,field,tsp,ip,icnt,i0,j0
        common / stor / yold,xstor,pxstor,zstor,pzstor,tstor,index
        common / cross / pr2,icross
        common / i1i4 / i1,i2,i3,i4
        common / trajectories / ncount1,ncount2
        common / picture / pic
        open(unit=9,file='pic.dat',status='unknown')
	open(unit=24,file='input_sfa.dat',status='old')
        open(unit=25,file='central.dat',status='unknown')
c
c
        do 6 i=-2000,2000
        do 5 j=-800,800
        pic(i,j)=0.
5       continue
6       continue
c
	read(24,*)omega
	read(24,*)field	
	read(24,*)ip
	read(24,*)ii1
	read(24,*)ii2
	read(24,*)jj1
	read(24,*)jj2
	read(24,*)pstep
        idum=1
        arg=1.
        ncount1=0
        ncount2=0
        pi=4.*atan(arg)
        ncycles=2.
        period=2.*pi/omega
        pulse=ncycles*period
        icom=cmplx(0.,1.)
	dummy3=1.e-40

        do 100 i=ii1,ii2,1
        i0=i
        icross1=0
        icross2=0
        do 90 j=jj1,jj2,1
        j0=j
        pz=pstep*i
        pr=pstep*j
        z1=(-pz+icom*sqrt(2.*ip+pr**2))*omega/field
        tsp=(-icom*log(z1+icom*sqrt(1.-z1**2)))/omega
        tsp1=cmplx(abs(dreal(tsp)),dimag(tsp))
        tsp2=cmplx(-abs(dreal(tsp)),dimag(tsp))
c
        tspre=cmplx(dreal(tsp1),0.)
        call fet2(tspre,omega,ncycles,field,et)
        call fat2(tsp1,omega,ncycles,field,at)
        call fatsq2(tsp1,omega,ncycles,field,atsq)
        call fgt2(tsp1,omega,ncycles,field,gt)
        call fatsqint2(tsp1,omega,ncycles,field,atsqint)
c        write(6,*)pz,pr,ip,pulse,tsp1,gt,atsqint
        dummy=cmplx(pulse,0.)
        call fgt2(dummy,omega,ncycles,field,gt2)
        call fatsqint2(dummy,omega,ncycles,field,atsqint2)
c        write(6,*)gt2,atsqint2
        s1=(0.5*pz**2+0.5*pr**2+ip)*(pulse-tsp1)+pz*(gt2-gt)+
     *     0.5*(atsqint2-atsqint)
        b1=(pi**2)/2./(2.*ip+pr**2)/(abs(et)**2)*
     *     exp(-2.*((2.*ip+pr**2)**(1.5))/3./abs(et))
c        write(6,*)s1,b1
c
        tspre=cmplx(dreal(tsp2),0.)
        call fet2(tspre,omega,ncycles,field,et)
        call fat2(tsp2,omega,ncycles,field,at)
        call fatsq2(tsp2,omega,ncycles,field,atsq)
        call fgt2(tsp2,omega,ncycles,field,gt)
        call fatsqint2(tsp2,omega,ncycles,field,atsqint)
        dummy=cmplx(pulse,0.)
        call fgt2(dummy,omega,ncycles,field,gt2)
        call fatsqint2(dummy,omega,ncycles,field,atsqint2)
c        write(6,*)gt2,atsqint2
        s2=(0.5*pz**2+0.5*pr**2+ip)*(pulse-tsp2)+pz*(gt2-gt)+
     *     0.5*(atsqint2-atsqint)
        b2=(pi**2)/2./(2.*ip+pr**2)/(abs(et)**2)*
     *     exp(-2.*((2.*ip+pr**2)**(1.5))/3./abs(et))
c        write(6,*)s2,b2
        pic(i,j)=0.25*b1*abs(exp(icom*(s1-s1))+exp(icom*(s2-s1)))**2
	dummy2=abs(pic(i,j))
c	write(6,*)dummy2,dummy3
	if(dummy2.lt.dummy3)pic(i,j)=0.
c        write(6,*)i,j,pic(i,j)
89      continue
90      continue
        icross=0
100	continue
101     format(601e14.5)
102 	format(2i6)
c
        do 200 i=-400,400
        write(9,195)(abs(pic(i,j)),j=-200,200)
        write(25,195)pstep*i,abs(pic(i,0))
195     format(4003e14.5)
200     continue
c
        stop
        end
c
c**********************************************************************
c
        subroutine fat(time,omega,n,field,at)
        real*8 omega,n,field
        complex*16 at,time
        at=field/omega*
     *    (0.5*cos(omega*time)-0.25*cos((n+1.)/n*omega*time)-
     *     0.25*cos((n-1.)/n*omega*time))
        return
        end
c
c**********************************************************************
c
        subroutine fet(time,omega,n,field,et)
        real*8 omega,n,field,time2
        complex*16 et,time
c        time2=dreal(time)
        et=field*
     *    (0.5*sin(omega*time)-0.25*(n+1.)/n*sin((n+1.)/n*omega*time)-
     *     0.25*(n-1.)/n*sin((n-1.)/n*omega*time))
        return
        end
c
c**********************************************************************
c
        subroutine fatsq(time,omega,n,field,atsq)
        real*8 omega,n,field
        complex*16 atsq,time
        atsq=(field**2)/(omega**2)*(3./16.+3./16.*cos(2.*omega*time)
     *     -0.25*cos(omega*time/n)
     *     +1./16.*cos(2.*omega*time/n)
     *     -0.125*cos((2.*n+1.)/n*omega*time)
     *     -0.125*cos((2.*n-1.)/n*omega*time)
     *     +1./32.*cos(2.*(n+1.)/n*omega*time)
     *     +1./32.*cos(2.*(n-1.)/n*omega*time))
        return
        end
c
c**********************************************************************
c
        subroutine fatsqint(time,omega,n,field,atsqint)
        real*8 omega,n,field
        complex*16 atsqint,time
        atsqint=(field**2)/(omega**2)*
     *     (3./16.*time+3./32./omega*sin(2.*omega*time)
     *     -0.25*n/omega*sin(omega*time/n)
     *     +1./32.*n/omega*sin(2.*omega*time/n)
     *     -0.125*n/(2.*n+1.)/omega*sin((2.*n+1.)/n*omega*time)
     *     -0.125*n/(2.*n-1.)/omega*sin((2.*n-1.)/n*omega*time)
     *     +1./64.*n/(n+1.)/omega*sin(2.*(n+1.)/n*omega*time)
     *     +1./64.*n/(n-1.)/omega*sin(2.*(n-1.)/n*omega*time))
        return
        end
c
c**********************************************************************
c
        subroutine fgt(time,omega,n,field,gt)
        real*8 omega,n,field
        complex*16 gt,time
        gt=field/(omega**2)*
     *     (0.5*sin(omega*time)
     *     -0.25*n/(n+1)*sin((n+1.)*omega*time/n)
     *     -0.25*n/(n-1)*sin((n-1.)*omega*time/n))
        return
        end
c
c**********************************************************************
c
        subroutine fat2(time,omega,n,field,at)
        real*8 omega,n,field,pi
        complex*16 at,time,fi
        pi=4.*atan(1.)
        fi=0.
        at=field/omega*cos(omega*time+fi)
        return
        end
c
c**********************************************************************
c
        subroutine fet2(time,omega,n,field,et)
        real*8 omega,n,field,time2,pi
        complex*16 et,time,fi
        pi=4.*atan(1.)
        fi=0.
c        time2=dreal(time)
        et=field*sin(omega*time+fi)
        return
        end
c
c**********************************************************************
c
        subroutine fatsq2(time,omega,n,field,atsq)
        real*8 time,omega,n,field,pi
        complex*16 atsq
        pi=4.*atan(1.)
        fi=0.
        atsq=((field/omega)**2)*(0.5+0.5*cos(2.*omega*time+fi))
        return
        end
c
c**********************************************************************
c
        subroutine fatsqint2(time,omega,n,field,atsqint)
        real*8 omega,n,field,pi
        complex*16 atsqint,time
        pi=4.*atan(1.)
        fi=0.
        atsqint=((field/omega)**2)*
     *     (0.5*time+0.25/omega*sin(2.*omega*time+fi))
        return
        end
c
c**********************************************************************
c
        subroutine fgt2(time,omega,n,field,gt)
        real*8 omega,n,field,pi
        complex*16 gt,time,fi
        pi=4.*atan(1.)
        fi=0.
        gt=field/(omega**2)*sin(omega*time+fi)
        return
        end
c
