#!/usr/bin/env python3
"""Short plain-language companion to Scheduling-Dynamics-Reference.pdf. Partner-safe."""
import pathlib
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.oxml.ns import qn
d=Document(); s=d.sections[0]
s.page_width,s.page_height=Inches(8.5),Inches(11)
s.left_margin=s.right_margin=Inches(1.2); s.top_margin=s.bottom_margin=Inches(1)
def st(n,size,color="1B211E",bold=False,before=0,after=8,line=1.2):
    x=d.styles[n];x.font.name="Calibri";x.font.size=Pt(size);x.font.bold=bold;x.font.color.rgb=RGBColor.from_string(color)
    rf=x.element.get_or_add_rPr().get_or_add_rFonts()
    for a in list(rf.attrib):
        if "Theme" in a: del rf.attrib[a]
    for a in("w:ascii","w:hAnsi","w:eastAsia","w:cs"): rf.set(qn(a),"Calibri")
    p=x.paragraph_format;p.space_before=Pt(before);p.space_after=Pt(after);p.line_spacing=line
st("Normal",11.5);st("Title",25,after=4,line=1.0);st("Heading 1",16,"2E599D",True,18,5,1.0);st("Heading 2",12.5,"1B211E",True,10,3,1.0);st("List Bullet",11.5,after=4)
b=d.styles["Title"].element.pPr.find(qn("w:pBdr"))
if b is not None: d.styles["Title"].element.pPr.remove(b)
H=lambda t:d.add_heading(t,1); h=lambda t:d.add_heading(t,2); P=lambda t:d.add_paragraph(t)
def B(*t):
    for x in t:d.add_paragraph(x,style="List Bullet")
d.add_paragraph("How scheduling works between people",style="Title")
P("Schedulers, clinicians and patients in home health").runs[0].font.color.rgb=RGBColor(0x5A,0x65,0x60)
P("This is background for the teams building our capacity and scheduling product. It describes how schedulers, clinicians and patients work things out with each other today, where that goes wrong, and what would help. We'll cover the voice agent separately.")
H("The short version")
P("The clinician is in the middle. On one side is the scheduler, who is trying to get every visit covered. On the other is the patient, who has to agree to be home and open the door.")
P("Either the clinician or the patient can say no. So a good schedule has to work for both of them, as well as for the branch.")
H("Schedulers and clinicians")
P("Most clinicians plan their own routine visits. Once a patient's plan is set, the scheduler usually gets involved only when something changes: a new patient, a cancellation, someone out sick, or a visit nobody can take.")
P("That means a lot of their contact is the scheduler asking for a favor. How the asking goes matters.")
h("What makes it harder today")
B("Schedulers can't easily see who really has room. They piece it together from several screens and a spreadsheet.",
  "Start times, lunch breaks and hard stops often live in the scheduler's memory. When that person is out, whoever covers gets it wrong.",
  "When a clinician has a cancellation and calls in for another visit, it can take two hours to hear back, or the visit is across town. Some have stopped calling.",
  "Requests for extra visits often come late and leave out the drive or the paperwork.",
  "The same helpful people tend to get asked every time.")
h("What would help")
B("Let both of them see the same week, including visits still waiting on insurance approval.",
  "Let clinicians set their own hours and limits, and respect them.",
  "Answer quickly when a clinician offers open time. “Nothing close by” is a fine answer.",
  "When asking for an extra visit, say where it is, how long it will take in total, and why that person.",
  "Make it easy to say yes, no, or “yes, if you can move my Thursday visit.”",
  "Let the scheduler pick up the phone when a call is the better way to ask.")
H("Clinicians and patients")
P("Clinicians usually call patients the day before to confirm, often in the evening on their own time. The first visit of the day matters most. If it starts at 8 or 9, the rest of the day tends to work. If the first patient wants 10:30, everything moves back.")
P("Patients have their own days to manage. They may have dialysis, a daughter who has to be there, or a hard time getting going in the morning. Being told “sometime Tuesday” can cost them the whole day.")
h("Getting to a time that works")
P("Experienced clinicians don't usually ask, “What time works for you?” They offer a window and give a reason: “I'd like to check your weight before breakfast. Can I come between 8 and 10?”")
P("If the patient hesitates, they ask why. Some reasons can't move, like dialysis or a caregiver's work hours. Others are preferences, and there may be room to talk.")
P("They also give a range instead of an exact time, because visits run long.")
h("When a patient says no")
P("“I don't feel like it today” can mean a lot of things. The patient may be in pain, worn out, tired of having people in the house, or not sure the visit is helping. Sometimes they just have company.")
P("That's why a “no” should go to the clinician and not simply cancel the visit. The clinician can find out what's going on, offer another time, or notice that something is wrong. If the answer is still no, that's the patient's right.")
h("What would help")
B("Send the routine reminders automatically, to patients who have agreed to get them.",
  "Send any “no” or “maybe” to the clinician, with the reason.",
  "Suggest a couple of times that fit the clinician's route and the patient's limits.",
  "Remember what we learn. If the daughter leaves at 11, the next clinician should already know.",
  "Tell patients early if the time changes or someone new is coming.")
H("How one change affects everyone")
P("Say a patient cancels tomorrow's 10:00 visit. The clinician finds a new day with the patient, but now has a gap. If the scheduler can see it right away, there may be another patient nearby who could be seen sooner. If not, the time is lost and nobody at the branch knows.")
P("Or a nurse calls out sick at 7:00 with six patients to see. Someone has to work out who can't wait, find people to cover, and call the patients. Today everyone stops what they're doing to sort it out. A product that puts the most urgent patients first and shows who is nearby would save a lot of that time.")
H("What we'd ask you to keep in mind")
B("The product suggests. People decide.",
  "A visit isn't settled until the clinician and the patient have both agreed.",
  "A clinician who says no to extra work shouldn't be marked down for it.",
  "Patients should only be contacted in ways they've agreed to.",
  "If a patient mentions something that sounds medical, get a clinician involved.",
  "If two products are involved, the patient should still get one answer.")
H("Where we'd like your help")
P("We're still working through some of this, including what can be automated by text or phone, how long to look for coverage before calling the patient, and how your two products will share information. We'd like to hear what you've seen work.")
P("We also still need to check parts of this with clinicians, schedulers and patients, so expect some of it to change. A more detailed reference with specific requirements is available when you need it.")
d.core_properties.title="How scheduling works between people";d.core_properties.author="Compassus Home Health"
d.save(pathlib.Path(__file__).parent/"Scheduling-People-Overview.docx")
