import os
import secrets
from datetime import datetime, timedelta, timezone

import click

from app.extensions import db
from app.models import Article, Category, Comment, Rating, User, WorkoutProgram
from app.repositories.user_repository import UserRepository
from app.services.article_service import ArticleService
from app.services.auth_service import AuthService


def register_cli(app):
    """Register custom Flask CLI commands."""

    @app.cli.command("create-admin")
    def create_admin():
        """Create or promote an administrator account securely."""
        username = os.environ.get("ADMIN_USERNAME") or click.prompt("Admin username", default="admin")
        email = os.environ.get("ADMIN_EMAIL") or click.prompt("Admin email", default="admin@ironforge.fit")
        password = os.environ.get("ADMIN_PASSWORD") or click.prompt(
            "Admin password", hide_input=True, confirmation_prompt=True
        )

        pw_err = AuthService.validate_password_strength(password)
        if pw_err:
            raise click.ClickException(pw_err)

        admin_role = UserRepository.get_or_create_role("admin")
        existing = UserRepository.get_by_email(email)
        if existing:
            existing.role_id = admin_role.id
            existing.is_active = True
            existing.set_password(password)
            db.session.commit()
            click.echo(f"Updated existing user '{existing.username}' as administrator.")
            return

        user = User(
            username=username.strip(),
            email=email.strip().lower(),
            role_id=admin_role.id,
            profile_image="/static/images/author-coach.jpg",
            bio="Head Strength & Conditioning Editor at IronForge.",
            is_active=True,
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        click.echo(f"Administrator '{user.username}' created successfully.")

    @app.cli.command("seed-db")
    def seed_db():
        """Populate the database with fitness categories, programs, and male-only editorial articles."""
        seed_database_records()
        click.echo("Database seeded with IronForge fitness content.")


def seed_database_records() -> None:
    """Idempotent seed function for categories, authors, 6 programs, and 12 articles."""
    UserRepository.get_or_create_role("admin")
    user_role = UserRepository.get_or_create_role("user")
    db.session.commit()

    # Editorial male authors (random unusable passwords; use `flask create-admin` for admin login)
    coach_marcus = UserRepository.get_by_username("marcus_vance")
    if coach_marcus is None:
        coach_marcus = User(
            username="marcus_vance",
            email="marcus@ironforge.fit",
            role_id=user_role.id,
            profile_image="/static/images/author-coach.jpg",
            bio="CSCS Strength Coach & Hypertrophy Specialist with 12+ years coaching natural male physique athletes.",
            is_active=True,
        )
        coach_marcus.set_password(secrets.token_urlsafe(32))
        db.session.add(coach_marcus)

    coach_daniel = UserRepository.get_by_username("daniel_brooks")
    if coach_daniel is None:
        coach_daniel = User(
            username="daniel_brooks",
            email="daniel@ironforge.fit",
            role_id=user_role.id,
            profile_image="/static/images/hero-male-athlete.jpg",
            bio="Sports Nutritionist and former competitive powerlifter focused on evidence-based strength protocols.",
            is_active=True,
        )
        coach_daniel.set_password(secrets.token_urlsafe(32))
        db.session.add(coach_daniel)
    db.session.commit()

    # 4 Categories
    category_specs = [
        ("Fitness", "fitness", "Strength training fundamentals, recovery science, and athletic longevity."),
        ("Muscle Building", "muscle-building", "Evidence-based hypertrophy protocols, volume landmarks, and physique development."),
        ("Nutrition", "nutrition", "Macro partitioning, protein timing, and lean-gaining meal strategies."),
        ("Workouts", "workouts", "Targeted gym sessions for chest, back, legs, arms, shoulders, and full body."),
    ]
    categories = {}
    for name, slug, desc in category_specs:
        cat = Category.query.filter_by(slug=slug).first()
        if cat is None:
            cat = Category(name=name, slug=slug, description=desc)
            db.session.add(cat)
        categories[slug] = cat
    db.session.commit()

    # 6 Workout Programs
    program_specs = [
        (
            "Beginner Full Body",
            "beginner-full-body",
            "Three foundational barbell and dumbbell sessions per week built to master movement patterns and add lean mass.",
            "/static/images/hero-male-athlete.jpg",
            "8 Weeks · 3 Days/Wk",
            "Beginner",
            "Full Body, Core, Posterior Chain",
            4.9,
        ),
        (
            "Push Pull Legs",
            "push-pull-legs",
            "Classic 6-day hypertrophy split grouping pressing, pulling, and lower-body mechanics for optimal recovery.",
            "/static/images/program-ppl.jpg",
            "12 Weeks · 6 Days/Wk",
            "Intermediate",
            "Chest, Back, Shoulders, Legs, Arms",
            4.9,
        ),
        (
            "Upper / Lower Split",
            "upper-lower-split",
            "High-frequency 4-day training template balancing heavy compound strength work with targeted hypertrophy.",
            "/static/images/workout-back.jpg",
            "10 Weeks · 4 Days/Wk",
            "Intermediate",
            "Upper Body, Quads, Hamstrings",
            4.8,
        ),
        (
            "Chest & Triceps",
            "chest-and-triceps",
            "Specialized upper-body pressing block emphasizing upper-chest thickness and triceps lockout strength.",
            "/static/images/workout-chest.jpg",
            "6 Weeks · Specialization",
            "Intermediate",
            "Pectorals, Anterior Delts, Triceps",
            4.7,
        ),
        (
            "Back & Biceps",
            "back-and-biceps",
            "Width and thickness pulling blueprint combining weighted pull-ups, heavy rows, and strict curl progressions.",
            "/static/images/workout-arms.jpg",
            "6 Weeks · Specialization",
            "Intermediate",
            "Lats, Rhomboids, Traps, Biceps",
            4.8,
        ),
        (
            "Leg Hypertrophy",
            "leg-hypertrophy",
            "High-output lower-body program built around deep squats, Romanian deadlifts, and unilateral quad work.",
            "/static/images/workout-legs.jpg",
            "8 Weeks · 2 Days/Wk",
            "Advanced",
            "Quadriceps, Hamstrings, Glutes, Calves",
            4.9,
        ),
    ]
    for title, slug, desc, img, duration, diff, muscles, rating in program_specs:
        if WorkoutProgram.query.filter_by(slug=slug).first() is None:
            db.session.add(
                WorkoutProgram(
                    title=title,
                    slug=slug,
                    description=desc,
                    image=img,
                    duration=duration,
                    difficulty=diff,
                    target_muscles=muscles,
                    rating=rating,
                )
            )
    db.session.commit()

    # 12 Fitness Articles (3 Muscle Building, 3 Workouts, 2 Nutrition, 2 Strength Training, 2 Recovery)
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    articles_data = [
        # 3 Muscle Building
        {
            "title": "Mechanical Tension: The Primary Driver of Muscle Hypertrophy",
            "slug": "mechanical-tension-primary-driver-hypertrophy",
            "subtitle": "Why controlled eccentrics and proximity to failure outperform reckless junk volume.",
            "description": "Learn how motor unit recruitment and slow, controlled lowering phases stimulate maximal myofibrillar growth.",
            "category": "muscle-building",
            "author": coach_marcus,
            "featured_image": "/static/images/hero-male-athlete.jpg",
            "is_featured": True,
            "reading_time": 7,
            "difficulty": "Intermediate",
            "target_muscle": "Full Body",
            "days_ago": 1,
            "content": """
<h2>Understanding Mechanical Tension</h2>
<p>Muscle fibers do not grow simply because you feel a burn or leave the gym exhausted. Growth is triggered when high-threshold motor units experience significant <strong>mechanical tension</strong> under load—especially as bar speed slows near muscular failure.</p>
<figure><img src="/static/images/workout-chest.jpg" alt="Male athlete performing barbell bench press"><figcaption>Controlling the eccentric phase keeps tension directly on the target muscle fibers.</figcaption></figure>
<h3>Three Rules for Productive Hypertrophy Sets</h3>
<ul>
  <li><strong>Control the eccentric:</strong> Take 2 to 3 seconds to lower the weight under full control.</li>
  <li><strong>Train 1–2 reps shy of failure:</strong> Stopping with 1–2 Reps in Reserve (RIR) maximizes stimulus without excessive fatigue.</li>
  <li><strong>Track progressive overload:</strong> Add 1 rep or 2.5 kg across sessions before adding extra sets.</li>
</ul>
<blockquote>Quality sets taken close to failure beat high-volume junk sets every single week.</blockquote>
""",
        },
        {
            "title": "Weekly Volume Landmarks for Natural Bodybuilders",
            "slug": "weekly-volume-landmarks-natural-bodybuilders",
            "subtitle": "Dialing in 10 to 20 hard sets per muscle group without burning out your recovery.",
            "description": "A practical framework for finding your Minimum Effective Volume and Maximum Recoverable Volume.",
            "category": "muscle-building",
            "author": coach_marcus,
            "featured_image": "/static/images/workout-back.jpg",
            "is_featured": True,
            "reading_time": 8,
            "difficulty": "Intermediate",
            "target_muscle": "Back & Chest",
            "days_ago": 3,
            "content": """
<h2>Finding Your Optimal Weekly Set Count</h2>
<p>Most natural lifters thrive between <strong>10 and 18 hard working sets per muscle group per week</strong>. Jumping straight to 25+ sets often stalls strength gains and spikes joint soreness.</p>
<h3>How to Periodize Volume</h3>
<ol>
  <li>Start week 1 at 10–12 sets per muscle group.</li>
  <li>Add 1–2 sets only when performance and recovery remain strong.</li>
  <li>Schedule a deload week every 5–6 weeks to dissipate accumulated fatigue.</li>
</ol>
""",
        },
        {
            "title": "Upper-Chest & Shoulder Width: The V-Taper Blueprint",
            "slug": "upper-chest-shoulder-width-v-taper-blueprint",
            "subtitle": "Prioritize clavicular pec fibers and lateral delts to build an athletic upper-body frame.",
            "description": "Exercise selection, bench angles, and lateral raise mechanics that create unmistakable upper-torso width.",
            "category": "muscle-building",
            "author": coach_daniel,
            "featured_image": "/static/images/workout-shoulders.jpg",
            "is_featured": False,
            "reading_time": 6,
            "difficulty": "Intermediate",
            "target_muscle": "Shoulders & Chest",
            "days_ago": 5,
            "content": """
<h2>Building the Clavicular Shelf</h2>
<p>A 30-degree incline dumbbell press aligns the line of pull directly with the upper pectoral fibers while minimizing front-delt takeover.</p>
<ul>
  <li><strong>30° Incline Dumbbell Press:</strong> 4 sets of 8–10 reps.</li>
  <li><strong>Cable Lateral Raises:</strong> 4 sets of 12–15 reps with a brief pause at the bottom stretch.</li>
  <li><strong>Chest-Supported Row:</strong> 3 sets of 10–12 reps for upper-back thickness.</li>
</ul>
""",
        },
        # 3 Workouts
        {
            "title": "Chest Workout: Heavy Pressing & Deep Stretch Hypertrophy",
            "slug": "chest-workout-heavy-pressing-hypertrophy",
            "subtitle": "A complete 50-minute pectoral session combining barbell strength and cable tension.",
            "description": "Build thicker, stronger pectorals with this structured 4-exercise chest workout.",
            "category": "workouts",
            "author": coach_marcus,
            "featured_image": "/static/images/workout-chest.jpg",
            "is_featured": True,
            "reading_time": 5,
            "difficulty": "Intermediate",
            "target_muscle": "Chest",
            "days_ago": 2,
            "content": """
<h2>Session Overview (50 Minutes)</h2>
<p>Start with heavy compound pressing while your nervous system is fresh, then finish with controlled stretch-focused isolation.</p>
<ul>
  <li><strong>Barbell Bench Press:</strong> 4 × 6–8 reps (Rest 2:30)</li>
  <li><strong>Incline Dumbbell Press (30°):</strong> 3 × 8–10 reps (Rest 2:00)</li>
  <li><strong>Weighted Parallel Bar Dips:</strong> 3 × 10–12 reps (Rest 90s)</li>
  <li><strong>Seated Cable Flyes:</strong> 3 × 12–15 reps (Rest 60s)</li>
</ul>
""",
        },
        {
            "title": "Back Workout: Pull-Ups, Rows, and Lat Thickness",
            "slug": "back-workout-pull-ups-rows-lat-thickness",
            "subtitle": "Target both vertical lat width and mid-back density in one focused pulling session.",
            "description": "Master scapular retraction and elbow path to turn every pulling rep into back growth.",
            "category": "workouts",
            "author": coach_marcus,
            "featured_image": "/static/images/workout-back.jpg",
            "is_featured": False,
            "reading_time": 5,
            "difficulty": "Intermediate",
            "target_muscle": "Back",
            "days_ago": 4,
            "content": """
<h2>Session Overview (55 Minutes)</h2>
<p>Think of your hands as hooks and drive your elbows toward your hips on every pull.</p>
<ul>
  <li><strong>Weighted Pull-Ups:</strong> 4 × 6–8 reps</li>
  <li><strong>Pendlay Barbell Rows:</strong> 4 × 8–10 reps</li>
  <li><strong>Single-Arm Dumbbell Row:</strong> 3 × 10–12 reps per side</li>
  <li><strong>Face Pulls:</strong> 3 × 15 reps for rear delts and posture</li>
</ul>
""",
        },
        {
            "title": "Leg Workout: Squat Strength & Quad-Dominant Volume",
            "slug": "leg-workout-squat-strength-quad-volume",
            "subtitle": "Build powerful quads and hamstrings with high-bar squats, RDLs, and leg presses.",
            "description": "A demanding 60-minute lower-body workout engineered for strength and size.",
            "category": "workouts",
            "author": coach_daniel,
            "featured_image": "/static/images/workout-legs.jpg",
            "is_featured": False,
            "reading_time": 6,
            "difficulty": "Advanced",
            "target_muscle": "Legs",
            "days_ago": 6,
            "content": """
<h2>Session Overview (60 Minutes)</h2>
<p>Brace your core before every descent and drive evenly through the mid-foot.</p>
<ul>
  <li><strong>High-Bar Barbell Back Squat:</strong> 4 × 6–8 reps</li>
  <li><strong>Romanian Deadlift:</strong> 3 × 8–10 reps</li>
  <li><strong>45-Degree Leg Press:</strong> 3 × 12–15 reps</li>
  <li><strong>Seated Leg Curl & Standing Calf Raise:</strong> 3 × 12–15 reps each</li>
</ul>
""",
        },
        # 2 Nutrition
        {
            "title": "Lean Bulking Macros: Fueling Muscle Without Excess Fat",
            "slug": "lean-bulking-macros-fueling-muscle",
            "subtitle": "How to set a 250–350 kcal surplus and hit optimal daily protein targets.",
            "description": "Stop dirty bulking. Use precision protein, carbohydrate timing, and steady weight-gain targets.",
            "category": "nutrition",
            "author": coach_daniel,
            "featured_image": "/static/images/nutrition-meal.jpg",
            "is_featured": True,
            "reading_time": 6,
            "difficulty": "Beginner",
            "target_muscle": "Nutrition",
            "days_ago": 2,
            "content": """
<h2>The Controlled Surplus Formula</h2>
<p>Aim for <strong>0.25% to 0.5% of bodyweight gained per week</strong>. Larger surpluses rarely accelerate muscle synthesis and mostly add unwanted adipose tissue.</p>
<ul>
  <li><strong>Protein:</strong> 1.8–2.2 g per kg of bodyweight daily.</li>
  <li><strong>Fats:</strong> 20–25% of total calories to support hormone production.</li>
  <li><strong>Carbohydrates:</strong> Fill remaining calories around your training window.</li>
</ul>
""",
        },
        {
            "title": "Pre- and Post-Workout Nutrition for Peak Gym Output",
            "slug": "pre-post-workout-nutrition-peak-output",
            "subtitle": "Simple meal timing strategies to keep glycogen topped up and recovery rapid.",
            "description": "What to eat 90 minutes before lifting and how to structure your post-session recovery meal.",
            "category": "nutrition",
            "author": coach_daniel,
            "featured_image": "/static/images/nutrition-meal.jpg",
            "is_featured": False,
            "reading_time": 5,
            "difficulty": "Beginner",
            "target_muscle": "Nutrition",
            "days_ago": 8,
            "content": """
<h2>Fueling the Training Window</h2>
<p>Consume 30–40 g of lean protein and 50–80 g of easily digestible carbohydrates 60–90 minutes prior to training for sustained strength across heavy sets.</p>
""",
        },
        # 2 Strength Training
        {
            "title": "Deadlift Mechanics: Setup, Slack Pull, and Lockout Power",
            "slug": "deadlift-mechanics-setup-slack-pull",
            "subtitle": "Eliminate lower-back rounding and add 20 kg to your pull with cleaner leverage.",
            "description": "A step-by-step technical breakdown of the conventional deadlift for strength athletes.",
            "category": "fitness",
            "author": coach_marcus,
            "featured_image": "/static/images/program-ppl.jpg",
            "is_featured": False,
            "reading_time": 7,
            "difficulty": "Intermediate",
            "target_muscle": "Posterior Chain",
            "days_ago": 7,
            "content": """
<h2>Pulling the Slack Out of the Bar</h2>
<p>Before the plates leave the floor, engage your lats, wedge your hips into position, and create upward tension on the barbell until you hear the plates click.</p>
""",
        },
        {
            "title": "Arm Workout: Supersetting Biceps and Triceps for Maximum Pump",
            "slug": "arm-workout-supersetting-biceps-triceps",
            "subtitle": "A fast, high-intensity 40-minute arm specialization routine for sleeve-stretching growth.",
            "description": "Pair incline curls with overhead triceps extensions to hit both long heads in the stretched position.",
            "category": "workouts",
            "author": coach_marcus,
            "featured_image": "/static/images/workout-arms.jpg",
            "is_featured": False,
            "reading_time": 4,
            "difficulty": "Beginner",
            "target_muscle": "Arms",
            "days_ago": 9,
            "content": """
<h2>Antagonist Superset Protocol</h2>
<p>Alternate biceps and triceps exercises with 45 seconds of rest to double training density without sacrificing load.</p>
<ul>
  <li><strong>EZ-Bar Curl + Overhead Rope Extension:</strong> 4 × 10–12 reps</li>
  <li><strong>Incline Dumbbell Curl + Cable Pushdown:</strong> 3 × 12–15 reps</li>
</ul>
""",
        },
        # 2 Recovery
        {
            "title": "Sleep & CNS Recovery: The Hidden Multiplier for Muscle Growth",
            "slug": "sleep-cns-recovery-hidden-multiplier",
            "subtitle": "Why 7.5 to 9 hours of quality sleep directly boosts testosterone, strength, and body composition.",
            "description": "Practical evening habits and recovery metrics every serious lifter should monitor.",
            "category": "fitness",
            "author": coach_daniel,
            "featured_image": "/static/images/recovery-stretch.jpg",
            "is_featured": False,
            "reading_time": 5,
            "difficulty": "Beginner",
            "target_muscle": "Recovery",
            "days_ago": 10,
            "content": """
<h2>You Grow Outside the Gym</h2>
<p>Training provides the stimulus; sleep and nutrition build the tissue. Chronic sleep restriction reduces muscle protein synthesis and blunts anabolic hormone output.</p>
""",
        },
        {
            "title": "Active Mobility & Warm-Up Routine Before Heavy Lifting",
            "slug": "active-mobility-warmup-heavy-lifting",
            "subtitle": "A 10-minute dynamic sequence to unlock hips, thoracic spine, and shoulders.",
            "description": "Prepare joints and prime your nervous system without wasting energy before your top sets.",
            "category": "fitness",
            "author": coach_marcus,
            "featured_image": "/static/images/recovery-stretch.jpg",
            "is_featured": False,
            "reading_time": 4,
            "difficulty": "Beginner",
            "target_muscle": "Mobility",
            "days_ago": 11,
            "content": """
<h2>10-Minute Pre-Lift Primer</h2>
<p>Skip long static stretches before heavy squats or presses. Use thoracic rotations, band pull-aparts, and hip airplanes to open range of motion dynamically.</p>
""",
        },
    ]

    for item in articles_data:
        if Article.query.filter_by(slug=item["slug"]).first() is None:
            cat = categories[item["category"]]
            pub_dt = now - timedelta(days=item["days_ago"])
            article = Article(
                title=item["title"],
                slug=item["slug"],
                subtitle=item["subtitle"],
                description=item["description"],
                content=item["content"].strip(),
                featured_image=item["featured_image"],
                author_id=item["author"].id,
                category_id=cat.id,
                status=Article.STATUS_PUBLISHED,
                is_featured=item["is_featured"],
                reading_time=item["reading_time"],
                difficulty=item["difficulty"],
                target_muscle=item["target_muscle"],
                published_at=pub_dt,
                created_at=pub_dt,
                updated_at=pub_dt,
                seo_title=item["title"],
                seo_description=item["description"],
            )
            db.session.add(article)
    db.session.commit()

    # Sample rating and comment if none exist
    first_article = Article.query.first()
    if first_article and Rating.query.count() == 0:
        db.session.add(Rating(user_id=coach_daniel.id, article_id=first_article.id, score=5))
        db.session.add(
            Comment(
                user_id=coach_daniel.id,
                article_id=first_article.id,
                content="Controlling the 3-second eccentric on bench and squats completely transformed my hypertrophy blocks.",
                status=Comment.STATUS_APPROVED,
            )
        )
        db.session.commit()
