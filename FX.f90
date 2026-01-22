subroutine FX(N,T,X,XDOT,F,RPAR,LRP,IPAR,LIP)
    implicit none
    integer:: N,nc,lip,lrp,i,j,GESTION
    double precision :: temp,pression,tb,t,hliq,puissance,HVAP
    double precision, dimension(N):: X, XDOT, F
    double precision, dimension(LRP):: RPAR
    integer, dimension(lip):: IPAR
    DOUBLE PRECISION, DIMENSION(:,:), ALLOCATABLE :: C,ALPHA
    DOUBLE PRECISION, DIMENSION(:,:), ALLOCATABLE :: COEFPSAT
    DOUBLE PRECISION, DIMENSION(:), ALLOCATABLE ::CPVAP,CPLIQ,HVAPO,k,gamm,psat,Y,Tbulle
    nc = (N-4)/2
ALLOCATE(COEFPSAT(1:5,1:NC),CPVAP(1:NC),CPLIQ(1:NC),HVAPO(1:NC),k(1:NC),gamm(1:NC),psat(1:NC))
ALLOCATE(C(1:NC,1:NC),ALPHA(1:NC,1:NC),Y(1:2*NC),TBULLE(1:NC))

    temp = X(2*NC+2)
    Puissance=RPAR(1)
    Pression=RPAR(2)
    DO I =1,NC
      HVAPO(I)=RPAR(2+I)
      CPVAP(I)=RPAR(2+NC+I)
      CPLIQ(I)=RPAR(2+2*NC+I)
    DO J=1,5
        COEFPSAT(J,I)=RPAR(2+3*NC+J+5*(I-1))
      enddo
      DO J=1,NC
        C(J,I)=RPAR(2+8*NC+J+3*(I-1))
        ALPHA(J,I)=RPAR(2+8*NC+NC*NC+J+3*(I-1))
      ENDDO
      Tbulle(i)=RPAR(2+NC*NC+12*NC-3+I)
    ENDDO

    GESTION=IPAR(1)


    DO I=1,2*NC
      Y(I)=X(I+1)
    ENDDO

    call NRTL(gamm,Y,TEMP,C,ALPHA,NC)
    call CALCULPSAT(COEFPSAT,TEMP,PSAT,NC)
    call equilibre(K,gamm,PRESSION,PSAT,NC)
    call mHL(Y,hliq,Cpliq,TEMP,NC,RPAR,IPAR,LRP,LIP)
    CALL mHv(Y,hvap,hvapo,CPliq,CPVAP,TbULLE,TEMP,NC)


        F(1)=(XDOT(1)+X(N)) !BMT
      do i=1, nc
         F(i+1)=(X(1)*XDOT(i+1)+X(i+1)*XDOT(1)+X(2*nc+4)*X(nc+i+1)) !BMP
         F(nc+1+i)=(X(nc+i+1)-K(i)*X(i+1)) !EQUILIBRE
      end do

        IF (GESTION==1) THEN ! SELON LA PARTIE DE LA DISTILLATION OU L'ON EST
          !L'EQUATION EN N-2 SERA LE DéBIT VAPEUR NUL(MONOPHASIQUE) OU LA SOMME DES Xi-Yi EST NULLE (DIPHASIQUE)

          F(N-2) = X(2*NC+4) !DéBIT VAPEUR NUL

        else

         F(N-2) = 0
         DO I=1,NC
           F(N-2)=F(N-2)+X(NC+1+I)-X(I+1) !EQUATION DE SOMMATION
         ENDDO

       endif

       F(N-1)= (X(N-1)-HLIQ) !�quations constitutives : MODELE D'ENTHALPIE

       F(N)=X(1)*XDOT(N-1)+X(N-1)*XDOT(1)+X(N)*HVAP-puissance !BE



DEALLOCATE(COEFPSAT,CPVAP,CPLIQ,HVAPO,k,gamm,psat)
DEALLOCATE(C,ALPHA,Y,TBULLE)


end subroutine
