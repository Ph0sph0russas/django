from rest_framework import serializers

from bakugan_tournaments.models import Tournament, Game, Participants_in_game, Application, Profile, Tournament_picture
from django.contrib.auth.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username']


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model=Profile
        fields="__all__"


class TournamentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tournament
        fields=['id', 'name', 'start_date', 'end_date', 'stages_count', 'prize', 'g_power_limit', 'rules', 'preview']


class TournamentPictureSerializer(serializers.ModelSerializer):
    class Meta:
        model=Tournament_picture
        fields="__all__"


class GameSerializer(serializers.ModelSerializer):
    tournament_instance = TournamentSerializer(read_only=True, source='tournament')
    class Meta:
        model = Game
        fields=['id', 'tournament', 'tournament_instance', 'place', 'start_date', 'end_date', 'stage', 'status']


class ApplicationSerializer(serializers.ModelSerializer):
    tournament_instance=TournamentSerializer(read_only=True, source='tournament')
    user_instance=UserSerializer(read_only=True, source='user')

    def create(self, validated_data): 
            if 'request' in self.context:
                if self.context['request'].user.profile.role!=1:
                    validated_data['user'] = self.context['request'].user
                if Application.objects.filter(user=validated_data.get('user'), tournament=validated_data.get('tournament')).exists():
                    return
            return super().create(validated_data)
    class Meta:
        model = Application
        fields=['id', 'name', 'team_name', 'tournament', 'tournament_instance', 'approval', 'user', 'user_instance', 'picture']


class ParticipantsSerializer(serializers.ModelSerializer):
    application_instance=ApplicationSerializer(read_only=True, source='application')
    game_instance = GameSerializer(read_only=True, source='game')
    def create(self, validated_data):
        if 'request' in self.context:
            if Participants_in_game.objects.filter(application=validated_data.get('application'), \
                                                   game=validated_data.get('game')).exists():
                return
        return super().create(validated_data)
    class Meta:
        model = Participants_in_game
        fields=['id', 'game', 'game_instance', 'application', 'application_instance', 'win_or_lose']

