import discord
from discord.ext import commands
import json
import db 
bot = commands.Bot(command_prefix='!', intents=discord.Intents.all(), help_command=None)

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user.name} - {bot.user.id}')
    print('------')

@bot.command()
async def hello(ctx):
    await ctx.send(f'hello! i\'m {bot.user.name},\nyour companion to help you discover your potential future career paths through a quiz with some personalized advice!\nuse !help to see the available commands.')

@bot.command()
async def help(ctx):
    await ctx.send(f'here are the available commands:\n﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌\n`!ping` - Check the bot\'s latency\n`!help` - Show this help message\n`!start` - Start the career quiz\n`!mycareer` - Check your saved career quiz result\n`!mycareer @user` - Check another user\'s saved career quiz result\n`!advice` - Get personalized career advice based on your quiz result\n`!aboutcareer job` - Learn about a specific career')
@bot.command()
async def ping(ctx):
    latency = round(bot.latency * 1000)
    await ctx.send(f'Pong! Latency is {latency}ms.')

class CareerQuizView(discord.ui.View):
    def __init__(self, user: discord.User, questions: list):
        super().__init__(timeout=180)
        self.user = user
        self.questions = questions
        self.current_q_index = 0
        self.scores = {}
        self.setup_buttons()

    def setup_buttons(self):
        self.clear_items()
        current_q = self.questions[self.current_q_index]
        
        for idx, option in enumerate(current_q["options"]):
            button = discord.ui.Button(
                label=option["label"],
                style=discord.ButtonStyle.primary,
                custom_id=f"opt_{idx}"
            )
            button.callback = self.create_callback(option["weights"])
            self.add_item(button)

    def create_callback(self, weights: dict):
        async def callback(interaction: discord.Interaction):
            # Ensure only the person who started the quiz can click buttons
            if interaction.user.id != self.user.id:
                await interaction.response.send_message("Start your own quiz with `!careerquiz`!", ephemeral=True)
                return

            # Add option weights to the user's running score
            for career, points in weights.items():
                self.scores[career] = self.scores.get(career, 0) + points

            self.current_q_index += 1

            # Check if there are more questions
            if self.current_q_index < len(self.questions):
                self.setup_buttons()
                embed = self.build_question_embed()
                await interaction.response.edit_message(embed=embed, view=self)
            else:
                await self.finish_quiz(interaction)

        return callback

    def build_question_embed(self):
        q_data = self.questions[self.current_q_index]
        embed = discord.Embed(
            title=f".𖥔 ݁ ˖Career Finder Quiz ({self.current_q_index + 1}/{len(self.questions)})⸝⸝\n﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌",
            description=f"**{q_data['question']}**",
            color=discord.Color.blurple()
        )
        embed.set_footer(text=f"-taking quiz: {self.user.display_name}")
        return embed

    async def finish_quiz(self, interaction: discord.Interaction):
        # Determine the highest scoring career
        top_career = max(self.scores, key=self.scores.get)
        
        # Save result to SQLite database
        await db.save_user_result(self.user.id, str(self.user), top_career, self.scores)

        # Format score breakdown
        breakdown = "\n".join(
            f"• **{career}:** {pts} pts"
            for career, pts in sorted(self.scores.items(), key=lambda x: x[1], reverse=True)
        )

        embed = discord.Embed(
            title="𖦹 Your Recommended Career Path\n﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌",
            description=f"⤷ Based on your answers, your top match is **{top_career}**!",
            color=discord.Color.green()
        )
        embed.add_field(name="⤷ Affinity Breakdown", value=breakdown, inline=False)
        embed.set_footer(text="Result saved! Type !mycareer anytime to view it again.")

        self.stop()
        await interaction.response.edit_message(embed=embed, view=None)

@bot.command()
async def aboutcareer(ctx, *, job: str):
    careers = {
        "software engineer": ("Software Engineer", "Software Engineers design, develop, and maintain software applications and systems, often working with programming languages and development tools."),
        "data scientist": ("Data Scientist", "Data Scientists analyze complex data to help make informed business decisions, often using statistical methods, machine learning, and data visualization techniques."),
        "ux/ui designer": ("UX/UI Designer", "UX/UI Designers focus on the user experience and interface design of applications, ensuring that products are user-friendly and visually appealing."),
        "it specialist": ("IT Specialist", "IT Specialists manage and support an organization's technology infrastructure, including hardware, software, and networks, ensuring smooth operation and security."),
        "entrepreneur": ("Entrepreneur", "Entrepreneurs create and manage their own businesses, taking on financial risks."),
        "project manager": ("Project Manager", "Project Managers plan, execute, and oversee projects to ensure they are completed on time and within budget."),
        "healthcare specialist": ("Healthcare Specialist", "Healthcare Specialists provide medical care and support in various healthcare settings."),
        "counselor": ("Counselor", "Counselors provide guidance and support to individuals dealing with personal, social, or psychological challenges."),
        "content creator": ("Content Creator", "Content Creators produce engaging content for various platforms, including social media, blogs, and videos."),
        "freelance consultant": ("Freelance Consultant", "Freelance Consultants offer expert advice and services to clients on a project-by-project basis."),
        "architect": ("Architect", "Architects design buildings and structures, ensuring they are functional, safe, and aesthetically pleasing."),
        "neuroscientist": ("Neuroscientist", "Neuroscientists study the nervous system and brain to understand how they function and develop treatments for neurological disorders."),
        "doctor": ("Doctor", "Doctors diagnose and treat illnesses, injuries, and medical conditions, often specializing in specific areas of medicine."),
        "psychologist": ("Psychologist", "Psychologists study human behavior and mental processes, providing therapy and conducting research to improve mental health.")
    }

    lookup = job.strip().lower()

    if lookup not in careers:
        await ctx.send("Invalid career path. Please choose from the available options.")
        return

    title_name, description = careers[lookup]

    embed = discord.Embed(
        title=".☘︎ ݁˖ Career Path Explanation",
        description=f"*About {title_name}:* {description}"
    )
    await ctx.send(embed=embed)

@bot.event
async def on_ready():
    await db.init_db()
    print(f"Logged in as {bot.user} | Database initialized.")

@bot.command()
async def start(ctx):
    """Starts an interactive career & profession quiz."""
    questions = await db.get_all_questions()
    if not questions:
        await ctx.send("No questions found in the database.")
        return

    view = CareerQuizView(ctx.author, questions)
    embed = view.build_question_embed()
    await ctx.send(embed=embed, view=view)

@bot.command(name="mycareer")
async def career(ctx, member: discord.Member = None):
    """Checks your (or another user's) saved career quiz result."""
    target = member or ctx.author
    result = await db.get_user_result(target.id)

    if not result:
        await ctx.send(f"{target.display_name} hasn't taken the quiz yet! Type `!start` to start.")
        return

    career, scores_json, taken_at = result
    scores = json.loads(scores_json)
    breakdown = "\n".join(f"• **{k}:** {v} pts" for k, v in sorted(scores.items(), key=lambda x: x[1], reverse=True))

    embed = discord.Embed(
        title=f"❤︎ {target.display_name}'s Career Profile\n﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌﹌",
        description=f"**⤷ Top Match:** {career}",
        color=discord.Color.gold()
    )
    embed.add_field(name="Score Breakdown", value=breakdown, inline=False)
    embed.set_footer(text=f"Last taken: {taken_at} UTC")
    await ctx.send(embed=embed)

@bot.command()
async def advice(ctx):
    """Provides personalized career advice based on the user's quiz result."""
    result = await db.get_user_result(ctx.author.id)

    if not result:
        await ctx.send("You haven't taken the quiz yet! Type `!start` to begin.")
        return

    career, scores_json, _ = result
    scores_json = json.loads(scores_json)

    # Generate advice based on the top career and scores
    advice_text = f"Based on your quiz results, your top recommended career path is **{career}**.\n\n"
    
    # Add personalized advice based on scores
    if career == "Software Engineer":
        advice_text += "You have a strong affinity for technology and problem-solving. Consider exploring software development, coding bootcamps, or computer science courses."
    elif career == "Data Scientist":
        advice_text += "Your analytical skills and interest in data make you a great fit for data science. Look into statistics, machine learning, and data analysis."
    elif career == "UX/UI Designer":
        advice_text += "Your creativity and design skills are well-suited for UX/UI design. Explore design tools, user experience principles, and portfolio building."
    elif career == "Entrepreneur":
        advice_text += "You have a knack for business and innovation. Consider starting your own venture or learning about business management and marketing."
    elif career == "Project Manager":
        advice_text += "Your organizational skills and leadership qualities make you ideal for project management. Look into certifications like PMP or Agile methodologies."
    elif career == "Healthcare Specialist":
        advice_text += "Your empathy and interest in health make you a great fit for healthcare roles. Explore medical training programs or healthcare certifications."
    elif career == "Counselor":
        advice_text += "Your interpersonal skills and empathy are perfect for counseling. Consider psychology courses or counseling certifications."
    elif career == "IT Specialist":
        advice_text += "Your technical skills are well-suited for IT roles. Explore networking, cybersecurity, or IT support certifications."
    elif career == "Content Creator":
        advice_text += "Your creativity and communication skills make you ideal for content creation. Focus on building a portfolio and understanding social media trends."
    elif career == "Freelance Consultant":
        advice_text += "Your expertise in a specific field can be leveraged as a freelance consultant. Build your personal brand and network with potential clients."
    elif career == "Architect":
        advice_text += "Your creativity and technical knowledge are perfect for architecture. Consider pursuing architecture degrees and gaining experience through internships."
    elif career == "Neuroscientist":    
        advice_text += "Your analytical and research skills make you a great fit for neuroscience. Explore neuroscience courses and research opportunities."
    elif career == "Doctor":
        advice_text += "Your dedication to helping others and medical knowledge make you ideal for a career in medicine. Consider medical school and clinical experience."
    elif career == "Psychologist":
        advice_text += "Your interest in human behavior and mental processes makes you a great fit for psychology. Explore psychology degrees and research opportunities."

    await ctx.send(advice_text)
    
bot.run('')