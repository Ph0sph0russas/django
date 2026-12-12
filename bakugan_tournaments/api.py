from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins, viewsets, serializers
from rest_framework.decorators import action
from rest_framework.response import Response

from openpyxl import Workbook

from django.http import HttpResponse, FileResponse
from django.contrib.auth.models import User
from django.contrib.auth import logout as django_logout
from django.contrib.auth import login as django_login
from django.contrib.auth import authenticate

from bakugan_tournaments.models import Tournament, Game, Participants_in_game, Application, Profile, Tournament_picture
from bakugan_tournaments.serializers import TournamentSerializer, GameSerializer, ParticipantsSerializer, ApplicationSerializer, ProfileSerializer, UserSerializer, TournamentPictureSerializer

class TournamentViewset(
    mixins.RetrieveModelMixin, 
    mixins.DestroyModelMixin, 
    mixins.CreateModelMixin, 
    mixins.UpdateModelMixin,
    mixins.ListModelMixin, 
    GenericViewSet
):
    queryset= Tournament.objects.all()
    serializer_class=TournamentSerializer
    @action(methods=['GET'], detail=False, url_path='generate-excel')
    def generate_excel(self, request, *args, **kwargs):
        wb = Workbook()
        ws = wb.active
        tournaments = self.get_queryset()

        for t in tournaments:
            ws.append([
                f"{t.name}",
                f"{t.start_date}-{t.end_date}",
                f"Количество стадий:{t.stages_count}",
                f"Ограничение силы: {t.g_power_limit}",
                f"Правила: {t.rules}",
            ])
        import io
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)

        response = FileResponse(
            buffer,
            as_attachment=True,
            filename=f"Выгрузка.xlsx"
        )
        return response    
    
class TournamentPictureViewset(
    mixins.RetrieveModelMixin, 
    mixins.DestroyModelMixin, 
    mixins.CreateModelMixin, 
    mixins.UpdateModelMixin,
    mixins.ListModelMixin, 
    GenericViewSet
):
    serializer_class=TournamentPictureSerializer
    def get_queryset(self):
        queryset=Tournament_picture.objects.all()
        tournament_id=self.request.query_params.get('tournament')
        if tournament_id is not None:
            queryset = queryset.filter(tournament_id=tournament_id)
        return queryset
    

class GameViewset(
    mixins.RetrieveModelMixin, 
    mixins.DestroyModelMixin, 
    mixins.CreateModelMixin, 
    mixins.UpdateModelMixin,
    mixins.ListModelMixin, 
    GenericViewSet
):
    queryset= Game.objects.all()
    serializer_class=GameSerializer

class ParticipantsViewset(
    mixins.RetrieveModelMixin, 
    mixins.DestroyModelMixin, 
    mixins.CreateModelMixin, 
    mixins.UpdateModelMixin, 
    mixins.ListModelMixin, 
    GenericViewSet
):
    queryset=Participants_in_game.objects.all()
    serializer_class=ParticipantsSerializer

class ApplicationViewset(
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.ListModelMixin,
    GenericViewSet
):
    queryset=Application.objects.all()
    serializer_class=ApplicationSerializer
    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_authenticated:
            return qs.none()
        if self.request.user.profile.role !=1:
            qs = qs.filter(user=self.request.user)
        return qs


class UsersViewset(mixins.ListModelMixin,
                GenericViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class ProfileViewset(mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.ListModelMixin,
    GenericViewSet
):
    
    queryset=User.objects.all()
    serializer_class=ProfileSerializer

    @action(detail=False, url_path="me", methods=['GET'])
    def get_me(self, request, *args, **kwargs):
        data = {
            'is_authenticated': self.request.user.is_authenticated
        }

        if self.request.user.is_authenticated:
            data.update({
                "username": self.request.user.username,
                "id": self.request.user.id,
                "role": self.request.user.profile.role
            })

        
        return Response(data=data)

    
    
    @action(detail=False, url_path="logout", methods=['POST'])
    def logout(self, request, *args, **kwargs):
        django_logout(self.request)
        return Response()

    @action(detail=False, url_path="login", methods=['POST'])
    def login(self, request, *args, **kwargs):
        username=self.request.data['username']
        password=self.request.data['password']
        success = False
        status_code=403
        user= authenticate(username=username, password=password)
        if user:
            success=True
            status_code=200
            django_login(self.request, user)
        

        return Response({
            'success': success
        }, status=status_code)
