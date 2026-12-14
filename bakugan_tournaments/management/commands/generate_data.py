from datetime import date

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User

from faker import Faker

from students.models import Student
from bakugan_tournaments.models import Tournament, Tournament_picture, Game, Participants_in_game, Application, Profile
import random
class Command(BaseCommand):
    def handle(self, *args, **options):
        fake = Faker(['ru_RU'])
        rules = ['Евро с докладом', 'Евро без доклада', 'Японские с докладом', 'Японские без доклада', 'Кастомные']
        prizes=['1000 рублей', '2000 рублей', 'Бакуган', '10 карт сп', '10 карт кв']
        tournaments=[]
        games=[]
        applications=[]
        users=[]
        for _ in range(10):
            tournaments.append(Tournament.objects.create(
                name=fake.city(),
                start_date=fake.date_between_dates(date(2026,1,1),date(2026,4,2)),
                end_date=fake.date_between_dates(date(2026,6,1), date(2026,10,4)),
                stages_count=fake.random_int(1,15),
                g_power_limit=random.randint(250,820),
                prize=random.choice(prizes),
                rules=random.choice(rules),
                preview="tournaments/image_test.jpg"
            ))
        statusesForGame=['Завершена', 'Не начата', 'Начата', 'Прервана']
        for _ in range(200):
            choicedTournament=random.choice(tournaments)
            start_date=fake.date_between(choicedTournament.start_date, choicedTournament.end_date)
            end_date=fake.date_between(start_date, choicedTournament.end_date)
            games.append(Game.objects.create(
                tournament=choicedTournament,
                place=fake.street_name(),
                start_date=start_date,
                end_date=end_date,
                stage=random.randint(1, choicedTournament.stages_count),
                status=random.choice(statusesForGame)
            ))
        for _ in range(400):            
            user = User.objects.create_user(
                username=fake.unique.user_name(),
                password="123"
            )

            user.profile.role = Profile.Role.participant
            user.profile.save()
            users.append(user)
        
        for _ in range(600):
            choicedTournament=random.choice(tournaments)
            applications.append(Application.objects.create(
                name=fake.user_name(),
                tournament=choicedTournament,
                approval= "True" if random.randint(0,1) else "False",
                team_name=fake.color_name(),
                picture="applications/istockphoto-2151669184-612x612.jpg",
                user=random.choice(users)
            ))
        for _ in range(len(applications)):
            Participants_in_game.objects.create(
                application=random.choice(applications),
                game=random.choice(games),
                win_or_lose="True" if random.randint(0,1) else "False"
            )

