C       PROGRAM AMP.FOR
C
        Implicit real*8 (a-h,o-z)
        Real*8 Omega,Lambda,Dummy,Sigma,Jsat,Omega0,Taugauss,Omegawidth,
     *     Spectrum,Omegastep,Norm,energyseed,areaseed,areapump,intenin,
     *     fluencin,intenout,fluenout,gain,gainder,loss,energypump,
     *     maximum,intens,stored0,loss2
        Integer i,j,nomega,Nofpasses,imaximum
        Dimension Omega(0:5000),Lambda(0:5000),Sigma(0:5000),
     *     Jsat(0:5000),Spectrum(0:5000),
     *     intenin(0:5000),fluencin(0:5000),intenout(0:5000),
     *     fluenout(0:5000),gain(0:5000),gainder(0:5000),
     *     intens(0:50,0:5000),loss2(0:5000)
c
c        Open(unit=7,file='amp.dat',status='unknown')
        Open(unit=8,file='ampinput.dat',status='old')
        Open(unit=9,file='summary.dat',status='unknown')
        Open(unit=10,file='intens.dat',status='unknown')
c	Open(unit=11,file='jsat.dat',status='unknown')
c
        Read(8,10)central,duration
10      Format(2f10.3)
c       central = central wavelength (nm)
c       duration = pulse duration (fsec)
c
        Read(8,20)energyseed,areaseed
c       energyseed = input energy of seed pulse (J)
c       areaseed = area of pulse (cm**2)
c
        Read(8,20)energypump,areapump
c       energypump = input energy of pump pulse (J)
c       areapump = area of pulse (cm**2)
        stored=energypump/areapump
        stored0=stored
c
20      Format(e14.3,f12.6)
        Read(8,30)Nofpasses
c       stored = the stored pump energy per area (J/cm**2)
c       Nofpasses = number of times amplification takes place
30      format(I5)
c
        Read(8,40)loss
40      format(f10.3)
        Omega0=1.e7/central
        Taugauss=duration/1.177
        Omegawidth=2.3548/taugauss*5305.17
        Nomega=5000
        Omegastep=1.
        Norm=0.
c
c       Initialization
c       **************
        Do 100 i=0,nomega
        Omega(i)=10000.+omegastep*i
        Lambda(i)=(1.e7)/Omega(i)
        Dummy=Omega(i)/1.e4
        Sigma(i)=(1.e-20)*(-69970.171+335008.66*dummy-
     *     649564.55*(dummy**2)+641126.59*(dummy**3)-
     *     323154.26*(dummy**4)+62435.1*(dummy**5)+
     *     7633.1536*(dummy**6)-3506.6565*(dummy**7))
ccc        Write(7,95)i,omega(i),sigma(i)
c
c       Sigma(i) is the emission cross section of Ti:Sapphire
c
95      Format(f14.4,6e14.4)
        Jsat(i)=(1.986e-23)*Omega(i)/Sigma(i)
c       Jsat(i) = the saturation energy of Ti:Sapphire (J/cm**2)
c	write(11,95)lambda(i),sigma(i),jsat(i)
c
        Spectrum(i)=
     *     exp(-((omega(i)-omega0)**2)/((omegawidth/2)**2)*.693)
	   Loss2(i)=1.-0.1*spectrum(i)
c       Spectrum(i) = the spectral distribution of the input 
c	   pulse
c       (unnormalized)
c
        Norm=norm+omegastep*spectrum(i)
100     continue
c
        Do 200 j=1,Nofpasses
c
c       *** starting the calculation of the j-th pass.
c
        Fluencin(0)=0.
        Fluenout(0)=0.
c       Fluencin(i) and fluenout(i) are the fluences that have entered
c       and left the amplifying medium during a pass, when the frequency
c       to be amplified has proceeded to omega(i) - units are (J/cm**2).
c
        Gainder(0)=0.
        Maximum=0.
c       maximum will be the maximum encountered intensity
        Imaximum=0
c       Imaximum will be the frequency where the maximum occurs
c
        Do 110 i=0,nomega
        If(j.eq.1) Intenin(i)=Spectrum(i)*energyseed/norm/areaseed
        If(j.ne.1) Intenin(i)=Intenout(i)*(1-loss)*loss2(i)
        If(i.eq.0) goto 105
        Fluencin(i)=fluencin(i-1)+intenin(i)*omegastep
        Fluenout(i)=fluenout(i-1)+intenout(i-1)*omegastep
105     continue
        Gain(i)=exp((stored-Fluenout(i)+Fluencin(i))/(jsat(i)))
c       Gain(i) is the small signal gain through the amplifying medium
c
        If(stored.lt.(stored0/10.))write(6,107)j-1
107     Format(' program terminated, gain < 1',//,
     *     ' no of passes completed = ',i5)
c        if(stored.lt.(stored0/10.)) stop ' '
        if(stored.lt.(stored0/10.)) goto 250
c       Security due to observed numerical instabilities
c
        If(i.eq.0)goto 106
        Gainder(i)=-gain(i)/jsat(i)*(fluenout(i)-fluenout(i-1)-
     *     fluencin(i)+fluencin(i-1))/omegastep
106     continue
c
        Intenout(i)=( exp(Fluencin(i)/Jsat(i))*
     *    Gain(i)*Intenin(i)+
     *    (exp(Fluencin(i)/Jsat(i))-1.)*Jsat(i)*gainder(i) )/
     *    (1+(exp(fluencin(i)/jsat(i))-1)*gain(i))
        Intens(j,i)=intenout(i)*(omega(i)/omega0)**2
c       intens(j,i) will become the intensity as a function of wavelength.
        if(intenout(i).gt.maximum)imaximum=i
        if(intenout(i).gt.maximum)maximum=intenout(i)
c       Equation (7.) from the paper by LeBlanc et al.
c
c        if(j.eq.1.or.j.eq.27)
c     *     Write(7,95)omega(i),Intenin(i),Fluencin(i),Gain(i),
c     *     Intenout(i),fluenout(i),Jsat(i)*gainder(i)
110     continue
c
c       *** completed the calculation of the j-th pass.
c
        do 150 i=0,imaximum
        if(intenout(i).le.(maximum/2.).and.intenout(i+1).gt.
     *     (maximum/2.))imin=i
150     continue
        do 155 i=imaximum,nomega
        if(intenout(i).ge.(maximum/2.).and.intenout(i+1).lt.
     *     (maximum/2.))imax=i
155     continue
c
        stored=stored-Fluenout(nomega)+Fluencin(nomega)
115     Format(I5,e14.6,3f12.6)
	If(j.eq.1)write(9,*)'Passes stored energy  output energy  bandwidth  peak'
        Write(9,115)j,stored*areaseed,
     *     Fluenout(Nomega)*areaseed,lambda(imin)-
     *     lambda(imax),lambda(imaximum)
c
200     continue
c
250     do 260 i=0,nomega
        write(10,255)lambda(i),(intens(j,i),j=1,50)
255     format(f12.6,51e14.4)
260     continue
c
        stop ' '
        end
