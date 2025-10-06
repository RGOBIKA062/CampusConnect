"""
Enhanced Notes Sharing Forms
Professional forms for PDF upload with subject categorization
"""

from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired, FileAllowed
from wtforms import (StringField, TextAreaField, SelectField, IntegerField, 
                    BooleanField, DateField, SubmitField, HiddenField)
from wtforms.validators import DataRequired, Length, Optional, NumberRange
from wtforms.widgets import TextArea
import datetime

class NoteUploadForm(FlaskForm):
    """Simplified and enhanced form for uploading notes"""
    
    # Step 1: Note Type Selection (First Priority)
    is_lab_note = BooleanField('This is a Lab Note/Report')
    
    # Step 2: Subject Information (Required)
    subject_code = StringField('Subject Code', 
                              validators=[DataRequired(), Length(min=2, max=20)],
                              render_kw={"placeholder": "e.g., CS101, PHY201, MATH301"})
    
    subject_name = StringField('Subject Name', 
                              validators=[DataRequired(), Length(min=3, max=200)],
                              render_kw={"placeholder": "e.g., Introduction to Programming"})
    
    # Step 3: Basic Information
    title = StringField('Note Title', 
                       validators=[DataRequired(), Length(min=3, max=200)],
                       render_kw={"placeholder": "Enter a descriptive title for your notes"})
    
    description = TextAreaField('Description', 
                               validators=[Optional(), Length(max=500)],
                               render_kw={"placeholder": "Brief description of the content...", "rows": 3})
    
    # Step 4: Content Organization
    unit_number = IntegerField('Unit Number', 
                              validators=[Optional(), NumberRange(min=1, max=20)],
                              render_kw={"placeholder": "Unit number (1-20)"})
    
    unit_name = StringField('Unit Name', 
                           validators=[Optional(), Length(max=200)],
                           render_kw={"placeholder": "e.g., Introduction to Algorithms"})
    
    # Step 5: Lab-specific fields (conditional)
    experiment_number = IntegerField('Experiment Number', 
                                    validators=[Optional(), NumberRange(min=1, max=50)],
                                    render_kw={"placeholder": "Lab experiment number"})
    
    experiment_title = StringField('Experiment Title', 
                                  validators=[Optional(), Length(max=200)],
                                  render_kw={"placeholder": "Title of the lab experiment"})
    
    lab_session_date = DateField('Lab Session Date', 
                                validators=[Optional()],
                                default=datetime.date.today)
    
    # Step 6: Academic Context (Optional)
    semester = SelectField('Semester', 
                          choices=[
                              ('', 'Select Semester'),
                              ('1', 'Semester 1'),
                              ('2', 'Semester 2'),
                              ('3', 'Semester 3'),
                              ('4', 'Semester 4'),
                              ('5', 'Semester 5'),
                              ('6', 'Semester 6'),
                              ('7', 'Semester 7'),
                              ('8', 'Semester 8')
                          ],
                          validators=[Optional()])
    
    academic_year = StringField('Academic Year', 
                               validators=[Optional(), Length(max=10)],
                               render_kw={"placeholder": "e.g., 2024-25"})
    
    # Step 7: Note Classification  
    note_type = SelectField('Note Type', 
                           choices=[
                               ('lecture', 'Lecture Notes'),
                               ('handwritten', 'Handwritten Notes'),
                               ('typed', 'Typed Notes'),
                               ('slides', 'Presentation Slides'),
                               ('summary', 'Summary/Revision Notes'),
                               ('lab_report', 'Lab Report'),
                               ('assignment', 'Assignment Solutions'),
                               ('question_paper', 'Question Papers'),
                               ('reference', 'Reference Material')
                           ],
                           default='lecture',
                           validators=[DataRequired()])
    
    # Step 8: File Upload
    file = FileField('Upload PDF File', 
                    validators=[
                        FileRequired(),
                        FileAllowed(['pdf'], 'Only PDF files are allowed!')
                    ])
    
    # Step 9: Access Control (Simplified)
    is_public = BooleanField('Make publicly available', default=True)
    allows_downloads = BooleanField('Allow downloads', default=True)
    
    # Submit
    submit = SubmitField('📤 Upload Notes')

class NoteSearchForm(FlaskForm):
    """Form for searching notes"""
    
    search = StringField('Search', 
                        render_kw={"placeholder": "Search notes, subjects, topics..."})
    
    subject_code = SelectField('Subject', 
                              choices=[('', 'All Subjects')],
                              validators=[Optional()])
    
    semester = SelectField('Semester', 
                          choices=[
                              ('', 'All Semesters'),
                              ('1', 'Semester 1'),
                              ('2', 'Semester 2'),
                              ('3', 'Semester 3'),
                              ('4', 'Semester 4'),
                              ('5', 'Semester 5'),
                              ('6', 'Semester 6'),
                              ('7', 'Semester 7'),
                              ('8', 'Semester 8')
                          ],
                          validators=[Optional()])
    
    note_type = SelectField('Type', 
                           choices=[
                               ('', 'All Types'),
                               ('handwritten', 'Handwritten'),
                               ('typed', 'Typed'),
                               ('slides', 'Slides'),
                               ('summary', 'Summary'),
                               ('lab_report', 'Lab Reports'),
                               ('assignment', 'Assignments'),
                               ('question_paper', 'Question Papers')
                           ],
                           validators=[Optional()])
    
    is_lab_note = SelectField('Lab Notes Only', 
                             choices=[
                                 ('', 'All Notes'),
                                 ('true', 'Lab Notes Only'),
                                 ('false', 'Theory Notes Only')
                             ],
                             validators=[Optional()])
    
    difficulty_level = SelectField('Difficulty', 
                                  choices=[
                                      ('', 'All Levels'),
                                      ('beginner', 'Beginner'),
                                      ('intermediate', 'Intermediate'),
                                      ('advanced', 'Advanced')
                                  ],
                                  validators=[Optional()])
    
    sort_by = SelectField('Sort By', 
                         choices=[
                             ('newest', 'Newest First'),
                             ('oldest', 'Oldest First'),
                             ('most_downloaded', 'Most Downloaded'),
                             ('highest_rated', 'Highest Rated'),
                             ('title', 'Title A-Z')
                         ],
                         default='newest',
                         validators=[Optional()])
    
    submit = SubmitField('Search')

class NoteAnnotationForm(FlaskForm):
    """Form for adding annotations to PDFs"""
    
    annotation_type = HiddenField(default='note')
    page_number = HiddenField()
    x_coordinate = HiddenField()
    y_coordinate = HiddenField()
    width = HiddenField()
    height = HiddenField()
    selected_text = HiddenField()
    
    content = TextAreaField('Annotation', 
                           validators=[DataRequired(), Length(min=1, max=1000)],
                           render_kw={"placeholder": "Add your annotation...", "rows": 3})
    
    color = SelectField('Color', 
                       choices=[
                           ('#ffff00', 'Yellow'),
                           ('#00ff00', 'Green'),
                           ('#ff6b6b', 'Red'),
                           ('#4dabf7', 'Blue'),
                           ('#ff922b', 'Orange'),
                           ('#c084fc', 'Purple')
                       ],
                       default='#ffff00')
    
    is_public = BooleanField('Share this annotation with others')
    
    submit = SubmitField('Add Annotation')

class NoteCommentForm(FlaskForm):
    """Form for commenting on notes"""
    
    content = TextAreaField('Comment', 
                           validators=[DataRequired(), Length(min=1, max=1000)],
                           render_kw={"placeholder": "Share your thoughts about these notes...", "rows": 4})
    
    submit = SubmitField('Post Comment')

class NoteRatingForm(FlaskForm):
    """Form for rating notes"""
    
    rating = SelectField('Rating', 
                        choices=[
                            ('5', '⭐⭐⭐⭐⭐ Excellent'),
                            ('4', '⭐⭐⭐⭐ Good'),
                            ('3', '⭐⭐⭐ Average'),
                            ('2', '⭐⭐ Below Average'),
                            ('1', '⭐ Poor')
                        ],
                        validators=[DataRequired()])
    
    comment = TextAreaField('Review Comment', 
                           validators=[Optional(), Length(max=500)],
                           render_kw={"placeholder": "Optional: Share your review...", "rows": 3})
    
    submit = SubmitField('Submit Rating')