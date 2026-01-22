PROGRAM BATCHDISTILLATION




IMPLICIT NONE

EXTERNAL :: FX,DFDX,DFDXDOT,GEX,DISCO,calcul_CPLIQ,CALCUL_TBULLE,CALCULPSAT,equilibre,LECTURE,mHL,mHv,NRTL
INTEGER :: NC,i,j,N,LRP,ITOL,ITASK,ISTATE,IOPT,LRW,LIW,MF,LG,LIP,GESTION,CHOIX_mHL
INTEGER, DIMENSION (:), ALLOCATABLE :: IWORK,JROOT,IPAR
DOUBLE PRECISION, DIMENSION (:), ALLOCATABLE :: Y,gamm,PSAT,K,Hvapo,Teb,Cpliq,Cpvap,X,XDOT,RPAR,ATOL,RWORK,BOOL,G,F
DOUBLE PRECISION, DIMENSION (:,:), ALLOCATABLE :: COEFPSAT,C,ALPHA
DOUBLE PRECISION :: TEMP,PRESSION,U,PUISSANCE,SS,HVAP,HLIQ,TBULLE,CPLIQUIDE,TB,T,TOUT,rtol

PRINT*,''
PRINT*,''
print*,'************************************************************************************************************'
PRINT*,'                BIENVENUE DANS LE PROGRAMME DE MODÉLISATION DE LA DISTILLATION DE RAYLEIGH                  '
print*,'************************************************************************************************************'
print*,"                 PROGRAMME ADAPTÉ À NC CONSTITUANTS                                                         "
print*,"                 (IL FAUDRA ADAPTER L'IMPRESSION DES RÉSULTATS)                                             "
print*,"                 ÉQUILIBRE LIQUIDE VAPEUR :CONVENTION SYMÉTRIQUE, APPROCHE GAMMA/PHI                        "
print*,"                 MODÈLE THERMODYNAMIQUE : NRTL                                                              "
print*,"                 CHOIX DU MODÈLE ENTHALPIQUE                                                                "
PRINT*,'                 RÉSOLUTION DU SYSTÈME ALGÉBRICO-DIFFÉRENTIEL PAR LA MÉTHODE DE GEAR                        '
print*,"                 DANS L'INTÉGRATEUR D.I.S.C.o ®                                                             "
print*,'************************************************************************************************************'
PRINT*,''
PRINT*,''

OPEN(UNIT=12,FILE='X.txt',STATUS='old',ACTION='READ')
  READ(12,*) NC !LECTURE DU NOMBRE DE CONSTITUANTS POUR ADAPTER LA LECTURE
  print *, 'Nombre de constituants', NC
CLOSE(UNIT=12)

PRINT*,''
PRINT*,''


N=2*NC+4
LG=1
LRP=3+9*NC+2*NC*NC
LRW=278+11*N+5*N*N+3*LG
LIP=7
LIW=251+36*N+5*N*N
ITOL = 2
MF=22
IOPT = 1
ITASK = 1
ISTATE = 1
RTOL = 1.d-4
TOUT=100.
T=0.


ALLOCATE (Y(1:2*NC),gamm(1:NC),PSAT(1:NC),K(1:NC),Hvapo(1:NC),Teb(1:NC),Cpliq(1:NC),Cpvap(1:NC),RWORK(1:LRW))
ALLOCATE (COEFPSAT(1:5,1:NC),C(1:NC,1:NC),ALPHA(1:NC,1:NC),X(1:2*NC+4),XDOT(1:2*NC+4),RPAR(1:LRP),ATOL(1:N),IWORK(1:LIW))
ALLOCATE (JROOT(1:LG),G(1:LG),BOOL(1:N),IPAR(1:LIP),F(1:N))

PSAT = 0
GAMM=0
K=0
Y=0
X=0
XDOT = 0
BOOL(:)=1
IWORK(:) = 0
JROOT(1) = 0
IWORK(70)=6
RWORK(:)=0
IPAR(:)= 0
F(:)=0.0
G(:)=0.0
!LECTURE DES DONNEES
CALL LECTURE(NC,Y,U,TEMP,PRESSION,PUISSANCE,Teb,Hvapo,Cpliq,Cpvap,COEFPSAT,C,ALPHA,RPAR)

! INITIALISATION DE LA TEMPERATURE DE BULLE à LA MOYENNE DES TBULLES DES CORPS PURS
TB = SUM(TEB)/NC


print*,'******************************************************'
PRINT*, 'TEMPERATURE DE BULLE INITIALE',TB
PRINT*,'(MOYENNE DES TEMPERATURES DE BULLES DES CONSTITUANTS)'
print*,'******************************************************'
PRINT*,''
PRINT*,''

!CALCUL DE TBULLE PAR LA RECHERCHE DE ZERO D'UNE FONCTION, METHODE DE NEWTON RAPHSON
print*,'******************************************************'
PRINT*,'    CALCUL DE LA TEMPERATURE DE BULLE DU MÉLANGE      '
print*,'******************************************************'
print*,'               METHODE MISE EN OEUVRE :                '
print*,'                  NEWTON RAPHSON                      '
PRINT*,'     CALCUL DE DÉRIVÉE PAR PERTURBATION NUMÉRIQUE     '
print*,'******************************************************'
PRINT*,''
PRINT*,''
CALL CALCUL_TBULLE(NC,Y,TB,C,ALPHA,COEFPSAT,PRESSION)
print*, 'TB CALCULÉE',TB

RPAR(LRP) = TB

print*,'******************************************************'
PRINT*,"         GESTION DU MODÈLE D'ENTHALPIE                "
print*,'******************************************************'
print*,'           CHOISIR LE MODÈLE   :                      '
print*,'        1/ MÉLANGE LIQUIDE IDÉAL                     '
PRINT*,"        2/ UTILISATION DES ENTHALPIES D'EXCÈS         "
print*,'******************************************************'
PRINT*,''
PRINT*,''

READ(*,*)CHOIX_mHL

DO WHILE (CHOIX_mHL /= 1 .AND. CHOIX_mHL/=2)
  PRINT*, 'VEUILLEZ CHOISIR ENTRE (1) ET (2) !!!'
  READ(*,*)CHOIX_mHL
  PRINT*, 'VOTRE CHOIX EST :',CHOIX_mHL
ENDDO

print*,'******************************************************'
PRINT*,"               GESTION D'EVENEMENT                    "
print*,'******************************************************'
print*,'        CHOISIR INITIALISATION :                      '
print*,'        1/ DEPART À TEMPERATURE = 300 K               '
PRINT*,'        2/ DEPART A TEMPERATURE DE BULLE DU MELANGE   '
print*,'******************************************************'
PRINT*,''
PRINT*,''

READ(*,*)GESTION

DO WHILE (GESTION /= 1 .AND. GESTION/=2)
  PRINT*, 'VEUILLEZ CHOISIR ENTRE (1) ET (2) !!!'
  READ(*,*)GESTION
ENDDO

IF (GESTION==2) THEN
  PRINT *, 'TEMPERATURE DE BULLE',TB
  temp=tb
ELSEIF (GESTION == 1) THEN
  PRINT*, 'TEMPERATURE INITIALE : ',TEMP, 'K'
ENDIF

IPAR(1)=GESTION
IPAR(2)=CHOIX_mHL

!CALCUL DES GAMMAi EN FONCTION DE LA COMPOSITION ET TEMPERATURE
call NRTL(gamm,Y,TEMP,C,ALPHA,NC)

!CALCUL DES PRESSIONS DE VAPEUR SATURANTE DES CONSTITUANTS EN FONCTION DE LA TEMPERATURE
call CALCULPSAT(COEFPSAT,TEMP,PSAT,NC)

!CALCUL DES CONSTANTES D'EQUILIBRE LIQUIDE VAPEUR
call equilibre(K,gamm,PRESSION,PSAT,NC)

! CALCUL DES COMPOSITIONS VAPEUR à L'EQUILIBRE
do i=1,NC
  Y(i+3)=K(i)*Y(i)
enddo






! INITIALISATION DU VECTEUR X POUR D.I.S.C.o

X(1) = U !CHARGE DU BOUILLEUR
do i=1,nc
  X(i+1) = Y(i) !FRACTIONS MOLAIRES LIQUIDE
enddo
DO I=1,NC
  X(I+1+NC)= X(I+1)*K(I) !FRACTIONS MOLAIRES VAPEUR
ENDDO
X(2*NC+2) = TEMP  !TEMPERATURE
CALL mHL(Y,hliq,Cpliq,TEMP,NC,RPAR,IPAR,LRP,LIP)
X(2*NC+3) = HLIQ  !ENTHALPIE LIQUIDE
X(2*NC+4) = 0 !DEBIT VAPEUR INITIAL

!VALEUR DE ATOL POUR D.I.S.C.o
ATOL(1)=1.d-3
DO I=1,2*NC
  ATOL(I+1) = 1D-6
enddo
ATOL(2*NC+2) = 1D-4
ATOL(2*NC+3) = 1.d-2
ATOL(2*NC+4) = 1.d-2

! INITIALISATION DU VECTEUR XDOT POUR D.I.S.C.o

XDOT(1) = 0 !VARIATION DE CHARGE DU BOUILLEUR NULLE CAR DEBIT VAPEUR NUL!

DO i=1,nc
  XDOT(i+1) = 0 !DXI/Dt !INITIALEMENT PAS D'EVAPORATION DONC PAS DE VARIATION DE COMPOSITION
enddo
  CALL calcul_CPLIQ(nc,Y,CPLIQUIDE,cpliq,temp,tbulle,RPAR,IPAR,LRP,LIP) !CP LIQUIDE CALCULEE COMME dHL/dT (PERTURBATION NUMERIQUE)
XDOT(2*NC+2) = PUISSANCE/(U*CPLIQUIDE) !dT/dt
XDOT(2*NC+3) = PUISSANCE/U !dhliq/dt
XDOT(2*NC+4) = 0 !PAS DE VARIATION DU DEBIT DE VAPEUR

CALL FX(N,T,X,XDOT,F,RPAR,LRP,IPAR,LIP)

DO I=1,N
  PRINT*,X(I),F(I),XDOT(I)
ENDDO





print*,'******************************************************'
PRINT*,'                  APPEL DE D.I.S.C.o                  '
print*,'******************************************************'
print*,'                 Veuillez patienter,                  '
print*,'               Simulation en cours...                 '
print*,'******************************************************'
PRINT*,''
PRINT*,''

OPEN(UNIT=69,FILE='RESULTATS.xls',STATUS='UNKNOWN')  !ouverture du fichier excel


  WRITE(69,'(*(g15.9,:,"' // ACHAR(9) // '"))') 't','charge U','x1','x2','x3','y1','y2','y3','TEMPERATURE','V'
  IF (GESTION==1) THEN
    WRITE(69,'(*(g15.9,:,"' // ACHAR(9) // '"))') t,(X(I),I=1,NC+1),('0',I=1,NC),X(2*NC+2),X(2*NC+4)
  ELSE
    WRITE(69,'(*(g15.9,:,"' // ACHAR(9) // '"))') t,(X(I),I=1,2*NC+2),X(2*NC+4)
  ENDIF

DO WHILE (ISTATE<3 .AND. ISTATE>=1)

    CALL DISCO(FX,DFDX,DFDXDOT,N,X,XDOT,T,TOUT,ITOL,RTOL,ATOL,ITASK,ISTATE,IOPT,RWORK,&
    & LRW,IWORK,LIW,MF,GEX,LG,JROOT,BOOL,RPAR,LRP,IPAR,LIP)



    TOUT=TOUT+1

    IF (ISTATE==3 .AND. GESTION == 1) THEN
      ISTATE = 1
      IPAR(1)=2
      GESTION = 2
    ENDIF


    IF (GESTION==1) THEN
      WRITE(69,'(*(g15.9,:,"' // ACHAR(9) // '"))') t,(X(I),I=1,NC+1),('0',I=1,NC),X(2*NC+2),X(2*NC+4)
    ELSE
      WRITE(69,'(*(g15.9,:,"' // ACHAR(9) // '"))') t,(X(I),I=1,2*NC+2),X(2*NC+4)
    ENDIF
enddo

CLOSE(69)





IF (ISTATE == 3) THEN
  print*,'******************************************************'
  PRINT*,'                  SORTIE DE D.I.S.C.o                 '
  print*,'******************************************************'
  print*,'                 SIMULATION FINIE                     '
  print*,'           RESULTATS DANS "RESULTATS.xls"             '
  print*,'******************************************************'
ELSE
  print*,'******************************************************'
  PRINT*,'                  SORTIE DE D.I.S.C.o                 '
  print*,'******************************************************'
  print*,'                 SIMULATION FINIE                     '
  print*,'           IL Y A UNE ERREUR DANS LA SIMULATION       '
  PRINT*,'                 ISTATE = ',ISTATE
  PRINT*,'                 TEMPS = ', T
  print*,'******************************************************'
ENDIF








DEALLOCATE(Y, GAMM, PSAT, K,Hvapo,Teb,Cpliq,Cpvap,RWORK)
deALLOCATE(COEFPSAT,C,ALPHA,X,XDOT,RPAR,ATOL,IWORK)
DEALLOCATE(JROOT,G,BOOL,IPAR,F)



end program
