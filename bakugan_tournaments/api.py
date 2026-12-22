import datetime

import pyotp
from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins, viewsets, serializers
from rest_framework.decorators import action
from rest_framework.response import Response

from openpyxl import Workbook

from django.http import FileResponse
from django.contrib.auth.models import User
from django.contrib.auth import logout as django_logout
from django.contrib.auth import login as django_login
from django.contrib.auth import authenticate
from django.db.models import Q, Avg, Count, Max, Min
from bakugan_tournaments.permission import TotpRequired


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
    permission_classes=[TotpRequired]
    queryset= Tournament.objects.all()
    serializer_class=TournamentSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        params = self.request.query_params
        if params.get('name'):
            qs = qs.filter(name__icontains=params['name'])
        if params.get('prize'):
            qs = qs.filter(prize__icontains=params['prize'])
        if params.get('rules'):
            qs = qs.filter(rules__icontains=params['rules'])
        if params.get('stages_count'):
            qs = qs.filter(stages_count=params['stages_count'])
        if params.get('g_power_limit'):
            qs = qs.filter(g_power_limit=params['g_power_limit'])
        if params.get('start_date'):
            qs = qs.filter(start_date=params['start_date'])
        if params.get('end_date'):
            qs = qs.filter(end_date=params['end_date'])
        return qs
    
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
    
    class StatsSerializer(serializers.Serializer):
        count=serializers.IntegerField()
        avg=serializers.FloatField()
        max=serializers.IntegerField()
        min=serializers.IntegerField()
    
    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats=Tournament.objects.aggregate(
            count=Count("*"),
            avg=Avg("g_power_limit"),
            max=Max("g_power_limit"),
            min=Min("g_power_limit")
        )
        serializer=self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class TournamentPictureViewset(
    mixins.RetrieveModelMixin, 
    mixins.DestroyModelMixin, 
    mixins.CreateModelMixin, 
    mixins.UpdateModelMixin,
    mixins.ListModelMixin, 
    GenericViewSet
):
    serializer_class=TournamentPictureSerializer
    permission_classes=[TotpRequired]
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
    queryset = Game.objects.select_related('tournament')
    serializer_class=GameSerializer
    permission_classes=[TotpRequired]
    def get_queryset(self):
        qs = super().get_queryset()
        params = self.request.query_params
        if params.get('tournament'):
            qs = qs.filter(tournament_id=params['tournament'])
        if params.get('place'):
            qs = qs.filter(place__icontains=params['place'])
        if params.get('start_date'):
            qs = qs.filter(start_date=params['start_date'])
        if params.get('end_date'):
            qs = qs.filter(end_date=params['end_date'])
        if params.get('stage'):
            qs = qs.filter(stage=params['stage'])
        if params.get('status'):
            qs = qs.filter(status__icontains=params['status'])
        return qs
    
    class StatsSerializer(serializers.Serializer):
        count=serializers.IntegerField()
        ended = serializers.IntegerField()
        notStarted = serializers.IntegerField()
        started = serializers.IntegerField()
        canceled = serializers.IntegerField()
        uniquePlaces=serializers.IntegerField()
    
    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
            stats=Game.objects.aggregate(
                count=Count("*"),
                ended=Count("id", filter=Q(status="Завершена")),
                notStarted=Count("id", filter=Q(status="Не начата")),
                started=Count("id", filter=Q(status="Начата")),
                canceled=Count("id", filter=Q(status="Прервана")),
                uniquePlaces=Count("place", distinct=True)
            )
            serializer=self.StatsSerializer(instance=stats)
            return Response(serializer.data)
    

class ParticipantsViewset(
    mixins.RetrieveModelMixin, 
    mixins.DestroyModelMixin, 
    mixins.CreateModelMixin, 
    mixins.UpdateModelMixin, 
    mixins.ListModelMixin, 
    GenericViewSet
):
    permission_classes=[TotpRequired]
    queryset = Participants_in_game.objects.select_related(
        'game',
        'game__tournament',
        'application',
        'application__user',
        'application__tournament',
    )
    serializer_class=ParticipantsSerializer
    def get_queryset(self):
            qs = super().get_queryset()
            params = self.request.query_params
    
            if params.get('tournament'):
                qs = qs.filter(game__tournament_id=params['tournament'])
            if params.get('stage'):
                qs = qs.filter(game__stage=params['stage'])
            if params.get('name'):
                qs = qs.filter(application__name__icontains=params['name'])
            if params.get('username'):
                qs = qs.filter(application__user__username__icontains=params['username'])
            if params.get('team_name'):
                qs = qs.filter(application__team_name__icontains=params['team_name'])
            if params.get('win_or_lose'):
                qs = qs.filter(win_or_lose=(params['win_or_lose'].lower() == 'true'))
    
            return qs
    
    class StatsSerializer(serializers.Serializer):
        count=serializers.IntegerField()
        winned=serializers.IntegerField()
        losed=serializers.IntegerField()
    
    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
            stats=Participants_in_game.objects.aggregate(
                count=Count("*"),
                winned=Count("id", filter=Q(win_or_lose=True)),
                losed=Count("id", filter=Q(win_or_lose=False))
            )
            serializer=self.StatsSerializer(instance=stats)
            return Response(serializer.data)    


class ApplicationViewset(
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.ListModelMixin,
    GenericViewSet
):
    permission_classes=[TotpRequired]
    queryset = Application.objects.select_related('user', 'tournament')
    serializer_class=ApplicationSerializer
    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_authenticated:
            return qs.none()
        if self.request.user.profile.role !=1:
            qs = qs.filter(user=self.request.user)
        params = self.request.query_params
        if params.get('name'):
            qs = qs.filter(name__icontains=params['name'])
        if params.get('username'):
            qs = qs.filter(user__username__icontains=params['username'])
        if params.get('team_name'):
            qs = qs.filter(team_name__icontains=params['team_name'])
        if params.get('tournament'):
            qs = qs.filter(tournament_id=params['tournament'])
        if params.get('approval') in ('true', 'false'):
            qs = qs.filter(approval=(params['approval'] == 'true'))
        return qs
    
    class StatsSerializer(serializers.Serializer):
        count=serializers.IntegerField()
        approved=serializers.IntegerField()
        notApproved=serializers.IntegerField()
    
    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
            stats=Application.objects.aggregate(
                count=Count("*"),
                approved=Count("id", filter=Q(approval=True)),
                notApproved=Count("id", filter=Q(approval=False)),
            )
            serializer=self.StatsSerializer(instance=stats)
            return Response(serializer.data)  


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

    @action(detail=False, url_path="refresh-totp", methods=['POST'])
    def refresh_totp(self, request, *args, **kwargs):
        random_str=pyotp.random_base32()
        
        
        self.request.user.profile.totp_key = random_str
        self.request.user.profile.save()
        k=pyotp.totp.TOTP(self.request.user.profile.totp_key)

        url=k.provisioning_uri(name=self.request.user.username, issuer_name="Турниры бакуган")
        return Response({
            "url": url
        })
    
    @action(detail=False, url_path="validate-totp", methods=["POST"])
    def validate_totp(self, request, *args, **kwargs):
        class InnerSerializer(serializers.Serializer):
            key=serializers.CharField()
        serializer=InnerSerializer(data=self.request.data)
        serializer.is_valid()

        k=pyotp.totp.TOTP(self.request.user.profile.totp_key)
        if k.verify(serializer.validated_data['key']):
            request.session["totp_activated"]=True
            request.session['totp_timeout'] = datetime.datetime.now().timestamp() + 1800
            return Response({'status': 'granted'})
        request.session["totp_activated"]=False
        return Response({'status': 'restricted'}, 403)
    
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
