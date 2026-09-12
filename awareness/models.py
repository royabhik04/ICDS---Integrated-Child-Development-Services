from django.db import models
from django.utils import timezone


class LanguageMaster(models.Model):
    """Supported languages for multilingual public nutrition awareness content."""

    code = models.CharField(max_length=10, unique=True, db_index=True, help_text="ISO language code e.g. en, hi, bn")
    name = models.CharField(max_length=50)
    is_default = models.BooleanField(default=False)

    class Meta:
        ordering = ['name']
        verbose_name = 'Language'
        verbose_name_plural = 'Languages'

    def __str__(self):
        return f"{self.name} ({self.code})"


class FoodCategory(models.Model):
    """Categorization for food items and Balanced Meal Builder roles."""

    MEAL_ROLE_CHOICES = [
        ('CARB_BASE', 'Carbohydrate Base (Cereals / Millets)'),
        ('PROTEIN_ANCHOR', 'Protein Anchor (Pulses / Legumes / Dairy / Eggs)'),
        ('VEGGIE_COMPONENT', 'Vegetable Component (Leafy / Root / Gourd)'),
        ('MICRONUTRIENT_BOOSTER', 'Micronutrient Booster (Citrus / Papaya / Nuts / Seeds)'),
        ('FATS_OILS', 'Essential Fats & Oils'),
    ]

    code = models.CharField(max_length=30, unique=True, db_index=True)
    name = models.CharField(max_length=100)
    meal_builder_role = models.CharField(max_length=30, choices=MEAL_ROLE_CHOICES, default='CARB_BASE')
    icon_class = models.CharField(max_length=50, default='bi-egg-fried')
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Food Category'
        verbose_name_plural = 'Food Categories'

    def __str__(self):
        return f"{self.name} ({self.get_meal_builder_role_display()})"


class FoodItem(models.Model):
    """Verified database-driven food composition and nutritional profile."""

    category = models.ForeignKey(FoodCategory, on_delete=models.CASCADE, related_name='foods')
    name = models.CharField(max_length=150, unique=True, db_index=True)
    regional_names = models.CharField(max_length=255, blank=True, help_text="Local names in Hindi, Bengali, Marathi, etc.")
    
    standard_serving_size_g = models.DecimalField(max_digits=6, decimal_places=1, default=100.0, help_text="Reference serving weight in grams")
    serving_unit = models.CharField(max_length=50, default='100g (Raw/Edible Portion)')

    # Macronutrients per standard serving
    calories_kcal = models.DecimalField(max_digits=6, decimal_places=1, default=0.0)
    protein_g = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    carbohydrates_g = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    fat_g = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    fiber_g = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)

    # Key Micronutrients per standard serving
    iron_mg = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    calcium_mg = models.DecimalField(max_digits=6, decimal_places=1, default=0.0)
    vitamin_a_mcg = models.DecimalField(max_digits=6, decimal_places=1, default=0.0)
    vitamin_c_mg = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    zinc_mg = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    folate_mcg = models.DecimalField(max_digits=6, decimal_places=1, default=0.0)
    potassium_mg = models.DecimalField(max_digits=6, decimal_places=1, default=0.0)

    # Verified Scientific Attribution (Credibility & Non-random provenance)
    source_name = models.CharField(max_length=200, default='Indian Food Composition Tables (IFCT) - ICMR-NIN')
    source_reference_url = models.URLField(blank=True, default='https://www.nin.res.in')
    dataset_version = models.CharField(max_length=50, default='IFCT 2017 Edition')
    last_verified_date = models.DateField(default=timezone.localdate)

    health_benefits = models.TextField(blank=True)
    local_availability = models.CharField(max_length=200, blank=True, help_text="e.g. Widely available year-round across rural & semi-urban markets")
    image = models.ImageField(upload_to='foods/', null=True, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Food Item'
        verbose_name_plural = 'Food Items'

    def __str__(self):
        return f"{self.name} ({self.calories_kcal} kcal / {self.serving_unit})"


class NutrientMaster(models.Model):
    """Reference Recommended Dietary Allowances (RDA) per nutrient across demographic groups."""

    code = models.CharField(max_length=20, unique=True, db_index=True)
    name = models.CharField(max_length=100)
    unit = models.CharField(max_length=20)
    
    daily_rda_child_under5 = models.DecimalField(max_digits=8, decimal_places=2, default=0.0)
    daily_rda_pregnant = models.DecimalField(max_digits=8, decimal_places=2, default=0.0)
    daily_rda_lactating = models.DecimalField(max_digits=8, decimal_places=2, default=0.0)
    daily_rda_adolescent_girl = models.DecimalField(max_digits=8, decimal_places=2, default=0.0)
    
    function_description = models.TextField(blank=True)
    deficiency_disorders = models.TextField(blank=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Nutrient Reference Standard'
        verbose_name_plural = 'Nutrient Reference Standards'

    def __str__(self):
        return f"{self.name} ({self.unit})"


class Recipe(models.Model):
    """Nutritious, low-cost, locally sourceable recipe catalog."""

    AGE_GROUP_CHOICES = [
        ('6_12_MONTHS', 'Infants (6 to 12 Months) - Purees & Mashes'),
        ('1_3_YEARS', 'Toddlers (1 to 3 Years) - Soft Balanced Foods'),
        ('3_6_YEARS', 'Preschoolers (3 to 6 Years) - Energy Dense Meals'),
        ('PREGNANT_MOTHERS', 'Pregnant Women - Iron & Folate Rich'),
        ('LACTATING_MOTHERS', 'Lactating Mothers - Calcium & Galactagogues'),
        ('ADOLESCENT_GIRLS', 'Adolescent Girls - Iron & Protein Boost'),
        ('ALL_FAMILY', 'General Family Nutrition'),
    ]

    DIFFICULTY_CHOICES = [
        ('EASY', 'Easy (Under 15 Mins)'),
        ('MEDIUM', 'Moderate (15–30 Mins)'),
        ('ADVANCED', 'Advanced (>30 Mins)'),
    ]

    title = models.CharField(max_length=200, db_index=True)
    age_group_suitability = models.CharField(max_length=25, choices=AGE_GROUP_CHOICES, default='3_6_YEARS', db_index=True)
    preparation_time_mins = models.PositiveIntegerField(default=20)
    difficulty_level = models.CharField(max_length=15, choices=DIFFICULTY_CHOICES, default='EASY')
    
    description = models.TextField()
    ingredients = models.TextField(help_text="Line by line ingredients with local measurements")
    preparation_steps = models.TextField(help_text="Numbered step-by-step cooking method")
    
    calories_per_portion = models.PositiveIntegerField(default=250)
    protein_per_portion_g = models.DecimalField(max_digits=4, decimal_places=1, default=6.0)
    iron_per_portion_mg = models.DecimalField(max_digits=4, decimal_places=1, default=2.5)
    nutrition_highlights = models.CharField(max_length=255, blank=True)
    
    language = models.ForeignKey(LanguageMaster, on_delete=models.CASCADE, default=1, related_name='recipes')
    source = models.CharField(max_length=150, default='ICDS POSHAN Recipe Repository')
    image = models.ImageField(upload_to='recipes/', null=True, blank=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_featured', 'title']
        verbose_name = 'Healthy Recipe'
        verbose_name_plural = 'Healthy Recipes'

    def __str__(self):
        return f"{self.title} ({self.get_age_group_suitability_display()})"


class NutritionGuide(models.Model):
    """Demographic-specific nutritional guideline manuals."""

    TARGET_CHOICES = [
        ('0_6_MONTHS', '0 to 6 Months: Exclusive Breastfeeding'),
        ('6_24_MONTHS', '6 to 24 Months: Complementary Feeding'),
        ('2_6_YEARS', '2 to 6 Years: Growth & Early Childhood Nutrition'),
        ('PREGNANT_WOMEN', 'Pregnant Mothers: Maternal Diet & Care'),
        ('LACTATING_MOTHERS', 'Lactating Mothers: Post-Partum Diet'),
        ('ADOLESCENT_GIRLS', 'Adolescent Girls: Anemia & Growth'),
    ]

    target_group = models.CharField(max_length=25, choices=TARGET_CHOICES, unique=True, db_index=True)
    title = models.CharField(max_length=200)
    language = models.ForeignKey(LanguageMaster, on_delete=models.CASCADE, default=1, related_name='guides')
    
    key_recommendations = models.TextField()
    foods_to_encourage = models.TextField()
    foods_to_avoid = models.TextField()
    feeding_frequency = models.CharField(max_length=200)
    micronutrient_focus = models.CharField(max_length=255)

    class Meta:
        ordering = ['target_group']
        verbose_name = 'Nutrition Guide by Age'
        verbose_name_plural = 'Nutrition Guides by Age'

    def __str__(self):
        return f"Guide: {self.get_target_group_display()}"


class MythFactItem(models.Model):
    """Myth vs Fact educational cards to dispel cultural misconceptions."""

    TOPIC_CHOICES = [
        ('BREASTFEEDING', 'Breastfeeding & Colostrum'),
        ('COMPLEMENTARY_FEEDING', 'Weaning & Complementary Feeding'),
        ('PREGNANCY_DIET', 'Dietary Restrictions in Pregnancy'),
        ('IRON_ANEMIA', 'Iron, Anemia & IFA Consumption'),
        ('MALNUTRITION', 'Malnutrition, Evil Eye & Health Beliefs'),
        ('GENERAL', 'General Nutrition & Sanitation'),
    ]

    language = models.ForeignKey(LanguageMaster, on_delete=models.CASCADE, default=1, related_name='myths_facts')
    topic_category = models.CharField(max_length=30, choices=TOPIC_CHOICES, default='GENERAL', db_index=True)
    myth_statement = models.TextField(help_text="Common misconception or superstitious belief")
    fact_explanation = models.TextField(help_text="Scientific truth and health reasoning")
    scientific_evidence = models.TextField(blank=True, help_text="WHO / ICMR guidance reference")
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ['topic_category', 'id']
        verbose_name = 'Myth vs Fact'
        verbose_name_plural = 'Myths vs Facts'

    def __str__(self):
        return f"Myth: {self.myth_statement[:60]}..."


class AwarenessArticle(models.Model):
    """Multilingual educational articles, infographics, and awareness media."""

    CATEGORY_CHOICES = [
        ('ARTICLE', 'Nutrition & Health Article'),
        ('INFOGRAPHIC', 'Visual Infographic'),
        ('VIDEO_GUIDE', 'Video Demonstration'),
        ('POLICY_UPDATE', 'Scheme & Policy Announcement'),
    ]

    language = models.ForeignKey(LanguageMaster, on_delete=models.CASCADE, default=1, related_name='articles')
    category = models.CharField(max_length=25, choices=CATEGORY_CHOICES, default='ARTICLE', db_index=True)
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    summary = models.TextField()
    content_html = models.TextField()
    
    target_audience = models.CharField(max_length=150, default='Mothers, Caregivers & Community')
    banner_image = models.ImageField(upload_to='awareness/', null=True, blank=True)
    video_embed_url = models.URLField(blank=True)
    
    is_published = models.BooleanField(default=True, db_index=True)
    published_date = models.DateField(default=timezone.localdate, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-published_date', '-id']
        verbose_name = 'Awareness Article & Media'
        verbose_name_plural = 'Awareness Articles & Media'

    def __str__(self):
        return f"[{self.get_category_display()}] {self.title} ({self.language.code})"
