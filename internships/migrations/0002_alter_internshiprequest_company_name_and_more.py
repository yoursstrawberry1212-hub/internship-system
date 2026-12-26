import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def migrate_old_students(apps, schema_editor):
    InternshipRequest = apps.get_model(
        'internships', 'InternshipRequest'
    )
    StudentProfile = apps.get_model(
        'internships', 'StudentProfile'
    )
    User = apps.get_model('accounts', 'CustomUser')

    db_alias = schema_editor.connection.alias

    for request in InternshipRequest.objects.using(db_alias).all():
        user = User.objects.using(db_alias).filter(
            pk=request.student_id
        ).first()

        if user is None:
            raise ValueError(
                f'User with ID {request.student_id} was not found.'
            )

        student_id = user.student_id or f'LEGACY-{user.id}'

        # Avoid duplicate student IDs
        if StudentProfile.objects.using(db_alias).filter(
            student_id=student_id
        ).exclude(user_id=user.id).exists():
            student_id = f'LEGACY-{user.id}'

        profile, created = StudentProfile.objects.using(
            db_alias
        ).get_or_create(
            user_id=user.id,
            defaults={
                'student_id': student_id,
                'gpa': 2.00,
                'major': user.faculty or 'Not specified',
            }
        )

        request.student_id = profile.id
        request.save(using=db_alias)


class Migration(migrations.Migration):

    dependencies = [
        ('internships', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AlterField(
            model_name='internshiprequest',
            name='company_name',
            field=models.CharField(max_length=150),
        ),

        migrations.AlterField(
            model_name='internshiprequest',
            name='status',
            field=models.CharField(
                choices=[
                    ('PENDING', 'Pending Approval'),
                    ('APPROVED', 'Approved'),
                    ('REJECTED', 'Rejected')
                ],
                default='PENDING',
                max_length=20
            ),
        ),

        migrations.CreateModel(
            name='StudentProfile',
            fields=[
                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID'
                    )
                ),
                (
                    'student_id',
                    models.CharField(max_length=20, unique=True)
                ),
                (
                    'gpa',
                    models.DecimalField(
                        decimal_places=2,
                        max_digits=3
                    )
                ),
                (
                    'major',
                    models.CharField(max_length=100)
                ),
                (
                    'user',
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='student_profile',
                        to=settings.AUTH_USER_MODEL
                    )
                ),
            ],
        ),

        # Convert old User references to StudentProfile references
        migrations.RunPython(
            migrate_old_students,
            migrations.RunPython.noop
        ),

        migrations.AlterField(
            model_name='internshiprequest',
            name='student',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='internship_requests',
                to='internships.studentprofile'
            ),
        ),
    ]
*.sqlite3.backup
db_backup.sqlite3