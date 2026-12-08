from django.contrib import admin
from bakugan_tournaments.models import Profile, Tournament, Game, Participants_in_game, Application, Tournament_picture
# Register your models here.
@admin.register(Tournament)
class TournamentsAdmin(admin.ModelAdmin):
    pass
@admin.register(Game)
class GamesAdmin(admin.ModelAdmin):
    pass
@admin.register(Participants_in_game)
class ParticipantsAdmin(admin.ModelAdmin):
    pass
@admin.register(Application)
class ApplicationsAdmin(admin.ModelAdmin):
    pass
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    pass
@admin.register(Tournament_picture)
class TournamentPicturesAdmin(admin.ModelAdmin):
    pass