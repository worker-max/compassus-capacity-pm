#!/usr/bin/env python3
"""Scheduling Dynamics Reference: scheduler-clinician and clinician-patient (partner-facing).

Writes scheduling-dynamics.html, Scheduling-Dynamics-Reference.pdf and the
INTERNAL source trace scheduling-dynamics-trace.md. Edit here, then re-run.
Vendor-safe by rule: no finances, vendor scoring, session quotes, named people or incidents.
"""
import math, pathlib, subprocess
HERE = pathlib.Path(__file__).parent
VER, DATE = "Draft v0.1", "December 2026"
BLUE, GREEN, GOLD, MAROON, INK = "#2E599D", "#4E8A5B", "#C6A01F", "#792E2E", "#1B211E"

# ---------- requirements: id-less; numbered in order. (title, text, test, priority, status, vars, INTERNAL source)
M, S = "Must", "Should"
C, P = "Confirmed", "Proposed"
REQ = [
("The agreement", [
 ("One shared agreement record", "Every visit has one record of day, window, clinician, purpose and contact route. Both partners' products read and write that record.", "Change the window in one product. The other shows it, and no second version exists.", M, P, "S-20", "Follows from DE-02 (three modules) and the two-partner build; not stated in a source"),
 ("Windows, never exact times", "Anything a patient sees or hears gives an arrival range.", "No patient message or screen contains a single clock time for arrival.", M, C, "S-20", "[T:398-399]; bottleneck dossier 8"),
 ("Honest status", "Proposed, offered, agreed and confirmed are different states. A visit is never shown as agreed until the patient has agreed.", "A visit planned by the clinician but not yet discussed shows as proposed.", M, P, "CO-01", "New. Extends process facts, five dispositions"),
 ("A history of every change", "Keep who changed the agreement, when, and why.", "Open any moved visit and see each earlier window with its reason.", M, P, "S-38", "New; decline reason gap in process facts"),
]),
("Needs and preferences", [
 ("Limits carry their reason", "Store what the limit is, whether it is fixed or flexible, why, who said it, and when it was last confirmed.", "“No mornings” cannot be saved as fixed without a reason.", M, P, "S-25 S-26 S-27", "Hard/soft split: process facts. Structure is new"),
 ("Fixed blocks, flexible informs", "A fixed limit stops a booking. A flexible one is shown and can be discussed.", "Dialysis on Tuesday blocks Tuesday afternoon. “Prefers after lunch” does not.", M, C, "S-25 S-32", "Process facts, day-before negotiation"),
 ("Caregiver visits need a person", "A visit that depends on a caregiver is never booked automatically.", "The product can suggest the window; it stays unbooked until a person confirms the caregiver.", M, C, "S-28 S-29 S-30 CO-06", "Workbook postures (Read); Patient tab archetypes"),
 ("Learn once, at the door", "The clinician can record a new fact during the visit, and it applies to the next booking for every discipline.", "The RN records a caregiver's hours. The PT sees them before calling.", M, C, "S-28 S-32", "CL-07; Clinician tab"),
 ("Old facts get checked", "Prompt a person to re-confirm a limit or preference once it is out of date.", "A preference past its review date is flagged, not silently applied or dropped.", S, P, "S-25", "S-25 note: a stale refusal causes a failed visit"),
]),
("Scheduler and clinician", [
 ("Both see the same week", "Scheduler and clinician work from one view: booked visits, limits, time off and what has been accepted.", "A change by either one shows for the other, with who made it.", M, P, "C-05 C-06 SH-05", "SCH-01, SCH-04; CN-28. Shared view is our design"),
 ("Pending visits are visible", "Visits waiting on authorization appear in the clinician's week, clearly marked as not yet bookable.", "A visit with no authorization is visible to the clinician and cannot be offered to the patient.", M, C, "S-01", "CN-22, CN-29"),
 ("Patterns belong to the clinician", "The clinician sets working days, start time, hard stop and protected blocks. Any scheduler can see them.", "A covering scheduler builds the day correctly without calling to ask.", M, C, "S-04 S-05 S-07 S-08 S-10", "SCH-04, CL-03; DE-09"),
 ("Accepted means held", "Show which visits a clinician has accepted. Moving one takes a conversation, not a drag and drop.", "The scheduler can tell accepted visits from open ones, and is prompted to call.", M, C, "S-38", "MASTER Important Constraint; discovery session"),
 ("The scheduler can make the ask", "The product prepares the ask. The scheduler chooses whether to send it or pick up the phone.", "Any ask can be made by a person, with the same information on screen.", M, C, "CO-09 C-09", "DE-10, CN-48, SCH-05, SCH-13"),
 ("Willingness is not predicted", "The product may show what a clinician has said they want. It never guesses who will say yes or books on that guess.", "No screen shows a likelihood of accepting.", M, C, "S-06 S-12 S-13", "Workbook Read posture; SCH-05, CL-04"),
 ("Spread the asks", "Show the scheduler who has been asked for extra work lately, so the same few are not asked every time.", "Before sending, the scheduler sees recent asks for each person suggested.", S, P, "S-12 S-13", "Clinician archetypes (resting patterns); field RN perspective s6 (AI-seeded)"),
 ("Care team at referral", "Recommend the full team when the referral arrives. A person approves it, and later visits go to that team.", "An approved team does not generate a new assignment task for each visit.", M, C, "S-15 S-22", "DE-05, CN-26"),
 ("Assistants by default", "Routine visits default to the LPN, PTA or COTA where scope, payer and patient need allow. The clinician can opt out.", "Opting out takes one step and records a reason.", M, C, "S-15", "DE-08, CN-45; recording the reason is ours"),
 ("Call-outs start with clinical need", "When a clinician calls out, list the affected patients by clinical priority and show who is near and available.", "A clinical manager can approve the priority order before anyone is moved.", M, C, "CO-09 S-31 S-33", "Bottleneck dossier 7; [T:191-194, 504-506]"),
]),
("Clinician control", [
 ("Recommend, then accept", "The product proposes. The clinician accepts, changes or declines. Nothing is placed on a calendar without a person's decision.", "No recommendation becomes a visit on its own.", M, C, "—", "DE-09, CN-43"),
 ("Personal limits hold", "Hard stop, approved time off and restrictions cannot be scheduled over. Lunch and documentation blocks are protected by default.", "A suggested visit that would end after the hard stop is not offered.", M, C, "SH-05 S-10 S-21 S-07 S-08", "CL-02, CL-05; workbook. Default protection of lunch/doc blocks is ours (Soft in workbook)"),
 ("Show the reason and the true size", "Every recommendation shows why this clinician, the drive time, the visit length and the documentation that follows.", "A clinician can see the whole time cost before answering.", M, P, "S-17 S-18 S-19", "Field RN perspective s3, s5 (AI-seeded hypothesis)"),
 ("Declining is safe and useful", "Decline and reassign capture a reason. Neither is scored against the clinician.", "The reason is stored and visible to the scheduler. No individual decline ranking exists.", M, P, "S-12 S-13", "Reason gap: process facts. No-penalty: AI-seeded hypothesis"),
 ("Hand-off to a supervised assistant", "A clinician can pass a routine visit to an LPN, PTA or COTA they supervise, within scope and payer rules, and can see that person's schedule.", "An RN moves a routine visit to an LPN without creating a scheduler task.", S, C, "S-15 S-37", "CN-24, CN-25, CN-08, CN-16"),
 ("Offer open time", "A clinician can offer a gap with a location and a reply-by time, and gets an answer by then, even if the answer is no.", "An offered gap is answered or released at the clinician's deadline.", S, P, "S-17 S-38", "Problem: CN-41. Mechanism new"),
]),
("Refusals and clinical safety", [
 ("Record what is underneath", "Capture the kind of refusal, plus the patient's own words. “Refused” alone is not enough.", "A refusal cannot be closed without a reason.", M, P, "S-25 S-39", "New taxonomy (playbook v0.2)"),
 ("Possible decline stops the rebook", "If a refusal mentions new pain, a fall, confusion or unusual fatigue, pause rebooking and alert a clinician. The product flags; it never judges.", "“I fell last night” alerts a clinician and does not offer Thursday.", M, P, "S-31 S-33", "New; consistent with Read posture on clinical variables"),
 ("Missed visits start a clock", "A missed visit shows the 48-hour physician-notice deadline and who owns it, and opens a rebook.", "The deadline is visible from the moment the visit is marked missed.", M, C, "S-38 S-39 CO-08", "CN-01"),
 ("Repeated refusals change the question", "Several refusals prompt a conversation about goals and the plan of care, not another time slot.", "The clinical manager sees the pattern with the recorded reasons.", S, P, "S-39", "New (playbook v0.2)"),
]),
("Confirming and changing", [
 ("Routine confirmations are automatic", "Send confirmations and reminders to patients who have agreed to receive them. Everyone else goes on a call list for a person.", "A patient without text consent gets no text and appears on the call list.", M, C, "CO-01 CO-02", "Bottleneck dossier 8; CN-09"),
 ("A “no” goes to a person", "A patient's decline never cancels the visit by itself. It goes to the clinician with the reason, while there is time to call.", "Patient replies “no.” The visit holds, and the clinician is alerted.", M, C, "CO-01 CO-07", "[T:402-403]"),
 ("Rebook inside the rules", "Offer only windows that fit the ordered frequency, the Sunday–Saturday week and the certification period. Date-bound visits are not freely moved.", "An OASIS visit cannot be dragged to a day outside its window.", M, C, "S-01 S-03 S-36 S-38", "CN-02, CN-03, CN-04"),
 ("Running late, one action", "The clinician reports a delay once. The product proposes new windows for the rest of the day and, once approved, tells each affected patient.", "One action updates three later patients after the clinician approves.", S, C, "CO-03", "[T:404-410]"),
 ("Patients can ask to change", "A patient can request a change through the channel they use, and knows what happens next.", "The request is acknowledged and shows as awaiting the clinician.", S, C, "CO-05 CO-07", "PT-11"),
 ("Coverage is told early", "If a different clinician is coming, or no one is confirmed, the patient hears early in the day, with the new person's name when known.", "When the coverage time limit passes, a person is prompted to call the patient.", M, C, "CO-09 S-22", "[T:518-522]; time limit undecided"),
]),
("Permission and contact", [
 ("Consent is per channel", "Text, email and sharing with family are separate consents, signed at the start-of-care visit. Each is enforced on its own.", "Email consent alone does not allow a text.", M, C, "CO-05", "CN-09"),
 ("Reach people their way", "Honor preferred channel, language and hearing needs on every message.", "A patient who cannot hear the phone is never contacted only by voice.", M, C, "CO-05 S-24", "PT-08"),
 ("Know who decides", "Show power of attorney, who may be spoken to, and any do-not-contact instruction before the first call.", "Opening a patient to call shows the right contact first.", M, C, "S-43* S-44*", "CN-11; variable-backlog S-43/S-44; S-43 has an ID collision"),
 ("Say as little as needed", "Messages and voicemails carry no diagnosis, visit type or clinical detail.", "No template can include a clinical field.", M, P, "—", "New; needs compliance sign-off"),
 ("Regional rules are settings", "Safety questions, calling rules and scripts differ by region and can be changed without a release.", "A region's required safety questions appear only there, and cannot be skipped.", M, C, "S-47*", "CN-10, CN-37; variable-backlog S-47"),
]),
("Measurement", [
 ("Measure the pattern, by branch", "Report the measures in section 8 by branch and discipline, never as an individual scorecard.", "No screen ranks named clinicians on refusals or declines.", S, P, "CO-12", "KPI tab for confirmation/no-show; no-ranking rule is ours"),
]),
]
n = 0
for g, rows in REQ:
    for i, r in enumerate(rows):
        n += 1; rows[i] = (f"IX-{n:02d}",) + r
TOTAL = n
IDX = {r[1]: r[0] for g, rows in REQ for r in rows}
def ix(*t): return " ".join(IDX[x] for x in t)

pages = []
def tag(t):
    k = {"Must":"must","Should":"should","Confirmed":"conf","Proposed":"prop"}[t]
    return f'<span class="tag {k}">{t}</span>'
def page(sec, title, lead, body, cls=""):
    pages.append((sec, title, lead, body, cls))
def table(head, rows, widths, cls=""):
    cg = "".join(f'<col style="width:{w}%">' for w in widths)
    h = "".join(f"<th>{x}</th>" for x in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="{cls}"><colgroup>{cg}</colgroup><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'

# ---------- cover art: two weeks of threads that only meet inside one window
def cover_art():
    # three weeks of threads: scheduler (gold), clinician (blue), patient (green). They meet twice.
    W, H = 1056, 816
    A, B = (470, 250), (800, 430)
    G, U, E = "#D9BB55", "#7FA4DB", "#8CC39A"
    o = []
    N = 44
    for i in range(N):
        t = i / (N - 1); k = 1 - abs(t - .5) * 2
        op, sw = .25 + .62 * k, .5 + .8 * k
        y0 = -120 + t * 760; ya = A[1] + (t - .5) * 64; wob = 40 * math.sin(i * 1.7)
        o.append(f'<path d="M-20 {y0:.1f} C180 {y0+wob:.1f} 330 {ya:.1f} {A[0]} {ya:.1f}" stroke="{G}" stroke-width="{sw:.2f}" opacity="{op:.2f}" fill="none"/>')
        yb = B[1] + (t - .5) * 64; bow = (t - .5) * 210
        o.append(f'<path d="M{A[0]} {ya:.1f} C{A[0]+120} {ya+bow:.1f} {B[0]-120} {yb+bow:.1f} {B[0]} {yb:.1f}" stroke="{U}" stroke-width="{sw+.15:.2f}" opacity="{min(1,op+.1):.2f}" fill="none"/>')
        y1 = 20 + t * 860; wob = 34 * math.sin(i * 1.7 + 1.1)
        o.append(f'<path d="M{B[0]} {yb:.1f} C{B[0]+90} {yb:.1f} {W-110} {y1+wob:.1f} {W+20} {y1:.1f}" stroke="{E}" stroke-width="{sw:.2f}" opacity="{op:.2f}" fill="none"/>')
    for (x, y), c1, c2 in ((A, G, U), (B, U, E)):
        o.append(f'<rect x="{x-21}" y="{y-46}" width="42" height="92" rx="3" fill="#10161A" stroke="#fff" stroke-width="1.4"/>')
        for q in range(12):
            yy = y - 37 + q * 6.7
            o.append(f'<path d="M{x-21} {yy:.1f} C{x-6} {yy:.1f} {x+6} {yy+(4.5 if q%2 else -4.5):.1f} {x+21} {yy:.1f}" stroke="{c1 if q%2 else c2}" stroke-width="1.4" fill="none"/>')
    return f'<svg class="art" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">{"".join(o)}</svg>'

cover = f'''<section class="page cover">{cover_art()}
<div class="ctop"><span>Compassus Home Health</span><span>Capacity &amp; Scheduling</span></div>
<div class="cbody"><h1>Two<br>relationships,<br>one visit</h1>
<p>How schedulers, clinicians and patients agree on care at home. A reference for the partners building the capacity and scheduling product.</p></div>
<div class="cfoot"><span>{VER} · {DATE}</span><span>Confidential. For named product partners only.</span></div></section>'''

# ---------- 1 read first
page("", "Read this first", "Every home visit depends on two relationships: the scheduler with the clinician, and the clinician with the patient. This document explains how each one works, where each one breaks, and what the product has to do about it.",
f'''<div class="cols c3">
<div><h3>What it covers</h3><p>What each person brings, the moments where they meet, how they ask and answer, who decides, and what happens when a change in one relationship lands on the other.</p>
<h3>What it leaves out</h3><p>The voice agent has its own document, which will build on this one. Capacity math, authorization workflow and payer rules are covered elsewhere and appear here only where they touch the patient.</p></div>
<div><h3>How to use it</h3><p>Sections 1 to 5 explain the work. Section 6 turns it into {TOTAL} numbered requirements, each with a test. Section 7 shows them working together. Section 8 lists what Compassus still has to decide.</p>
<p>Codes such as <b>S-20</b> refer to the Compassus variable inventory. An asterisk marks a code that is reserved but not final.</p>
<h3>Release order</h3><p>The first product release shows information and automates nothing. “Must” means the finished product cannot go without it, not that it belongs in release one.</p></div>
<div><h3>Reading the labels</h3>
<p>{tag(C)} Established in Compassus discovery work.</p><p>{tag(P)} Our design position. Not yet tested with field clinicians or patients. Challenge it.</p><p>Descriptions of what clinicians, schedulers and patients think or feel are working descriptions. They still need checking with the people themselves.</p>
<h3>How far the product goes</h3>
<p><b>Control.</b> The product acts by rule.<br><b>Assist.</b> The product proposes and a person confirms.<br><b>Read.</b> The product shows it and a person decides.</p></div></div>
<div class="toc">'''+"".join(f"<div><b>{a}</b><span>{b}</span></div>" for a,b in [("1","The people"),("2","Scheduler and clinician"),("3","Clinician and patient"),("4","Where they connect"),("5","Who decides"),("6","Requirements"),("7","Walk-throughs"),("8","Decisions and measures")])+"</div>")

# ---------- people map
def people_svg():
    o=['<svg viewBox="0 0 960 400" class="fig">']
    cols=[(110,GOLD,"Scheduler","Fills the week for the whole branch",["Every order placed in time","Every gap covered","Goodwill to ask again tomorrow"]),
          (480,BLUE,"Clinician","Runs their own day and caseload",["A day that can actually be done","A say in what is added","Patients they know"]),
          (850,GREEN,"Patient and caregiver","Opens the door, or doesn't",["To know who is coming, and when","A life that fits around care","To be heard"])]
    for x,c,a,b,need in cols:
        o.append(f'<rect x="{x-106}" y="20" width="212" height="84" rx="4" fill="{c}"/><text x="{x}" y="56" text-anchor="middle" style="fill:{INK if c==GOLD else "#fff"};font-size:18px;font-weight:600">{a}</text><text x="{x}" y="79" text-anchor="middle" style="fill:{INK if c==GOLD else "#fff"};font-size:11.4px">{b}</text>')
        o.append(f'<text x="{x}" y="296" text-anchor="middle" class="eh">What they need</text>')
        for i,q in enumerate(need): o.append(f'<text x="{x}" y="{319+i*21}" text-anchor="middle" style="font-size:12.6px">{q}</text>')
    def link(x1,x2,t1,l1,l2,cur):
        m=(x1+x2)/2
        o.append(f'<path d="M{x1} 48H{x2}" stroke="{INK}" stroke-width="1.3"/><path d="M{x2-6} 44L{x2} 48L{x2-6} 52" stroke="{INK}" stroke-width="1.3" fill="none"/><path d="M{x2} 78H{x1}" stroke="{INK}" stroke-width="1.3"/><path d="M{x1+6} 74L{x1} 78L{x1+6} 82" stroke="{INK}" stroke-width="1.3" fill="none"/>')
        o.append(f'<rect x="{m-122}" y="136" width="244" height="102" rx="4" fill="#fff" stroke="{INK}" stroke-width="1"/><path d="M{m} 78V136" stroke="{INK}" stroke-width="1" stroke-dasharray="3 3"/>')
        o.append(f'<text x="{m}" y="161" text-anchor="middle" class="et" style="font-size:15px">{t1}</text>')
        for i,q in enumerate(l1): o.append(f'<text x="{m}" y="{183+i*17}" text-anchor="middle" class="es">{q}</text>')
        o.append(f'<text x="{m}" y="{183+len(l1)*17+4}" text-anchor="middle" style="font-size:12px;font-weight:600">{cur}</text>')
    link(216,374,"The ask",["Visits, gaps and favors move across.","The clinician can say no.",],None,"Runs on fairness and speed")
    link(586,744,"The agreement",["Days, windows and reasons move across.","The patient can say no.",],None,"Runs on trust and reliability")
    o.append('</svg>');return "".join(o)
page("1","Two relationships, one visit","The clinician is in the middle. A promise made to a patient limits what a scheduler can ask, and a scheduler's change can break a promise the clinician already made.",
 people_svg()+'<p class="kick">The clinician and the patient can each say no. Until both have said yes, a schedule is only a proposal, however well it is optimized.</p>')
# ---------- elements
H=["Element","What it means in practice","Codes","Fixed or flexible","Product"]
W5=[19,47,13,11,10]
page("1","What the clinician brings","The clinician sits in both relationships. They plan their own routine week, largely unaided, and answer to the branch and the patient at the same time.",
 table(H,[
 ["<b>Clinical priority</b>","Who must be seen today, who can wait. Wound care, IVs, labs and catheters have their own timing.","S-31 S-33","Fixed","Read"],
 ["<b>Time off and hard stop</b>","A boundary with work. Scheduling over it costs trust as well as the visit.","SH-05 S-10 S-21","Fixed","Control for time off; Assist for hard stop"],
 ["<b>Shape of the day</b>","Start time, lunch, documentation, a mid-day break. Often built around family.","S-04 S-05 S-07 S-08 S-09","Flexible, if asked","Assist"],
 ["<b>Route</b>","Real drive time, including bridges, traffic and parking. The first visit of the day sets everything after it.","S-14 S-17 S-18 S-19","Mostly flexible","Control the math; Assist the order"],
 ["<b>Full workload</b>","Visit, drive, note and phone calls. A day can look open and still be full.","C-05 S-11 CO-12","Has a ceiling","Assist"],
 ["<b>Scope and competency</b>","What they are licensed and skilled to do. Competency records are often incomplete.","S-15 S-16","Fixed","Control for license; Assist for skill"],
 ["<b>Willingness to stretch</b>","A favor they choose to give. It depends on the relationship and on being asked, not told.","S-06 S-12 S-13","Theirs to give","Read"],
 ["<b>Knowledge of the patient</b>","What they have learned at the door. Today, little of it returns to the schedule.","S-22","Grows each visit","Assist"],
 ["<b>Conversation skill</b>","How well they can land a time or work through a refusal. Newer clinicians find this hardest.","—","Can be learned","Support it"],
 ],W5,"el"),"blue")

mh=["","Moment","To settle","Today","What the product does","What stays human"]
def mt(rows,s): return table(mh,[[f'<span class="num">{s+i}</span>',f"<b>{a}</b>",b,c,d,e] for i,(a,b,c,d,e) in enumerate(rows)],[4,14,17,20,27,18],"mo")
# ---------- scheduler and clinician
page("2","What the scheduler brings","After the plan of care is set, routine visits create no scheduler work unless something changes. So the relationship runs on assignments, exceptions and favors.",
 table(H,[
 ["<b>A read of who has room</b>","Pieced together from several screens and a spreadsheet. The number they see is often not the true one.","C-06 C-08 SH-05","Changes hourly","Control"],
 ["<b>The deadlines</b>","Every order placed inside its window, matched to the right license.","S-01 S-03 S-15","Fixed","Control"],
 ["<b>A map of real skills</b>","Who can truly do a complex wound, whatever the record says.","S-16","Tacit","Assist"],
 ["<b>A map of willingness</b>","Who to call at 3 on a Friday, and who never says yes. It lives in one person's head and leaves when they do.","S-12 S-13 C-09","Theirs to hold","Read"],
 ["<b>Memory of each clinician's pattern</b>","Start times, lunches, hard stops. Kept in memory and on sticky notes, so a covering scheduler gets it wrong.","S-04 S-05 S-08 S-10","Should be on record","Assist"],
 ["<b>Local knowledge</b>","The bridge that splits one zip code in two. The road nobody crosses at 4.","SH-06 S-17","Slow to change","Assist"],
 ["<b>News from patients</b>","Refusals and caregiver hours that arrive by phone and go out of date.","S-25 S-28 S-30","Goes stale","Read"],
 ["<b>Balance across the week</b>","Early visits, even days, no Friday pile-up. Lost first when the day gets busy.","S-40 S-41 S-42","Flexible","Assist"],
 ["<b>Goodwill</b>","Coverage happens because someone built a relationship first.","CO-09","Earned slowly","Protect it"],
 ],W5,"el"),"gold")
SM=[
("Setting the team","Who will care for this patient?","Assigned discipline by discipline, with a task for each.","Recommend the full team at referral, with reasons.","Approving the team."),
("Assigning the visits","Who takes what the plan ordered?","The clinician plots the visits. The scheduler assigns them.","Assign to the approved team. Default routine visits to assistants.","Exceptions, and any opt-out."),
("Sharing limits","When can this person really work?","In the scheduler's memory. Time off is sometimes booked over.","Hold the clinician's own limits where every scheduler sees them.","Asking someone to flex."),
("Waiting on authorization","What is coming that isn't on the calendar?","The scheduler carries it in their head. The clinician is surprised.","Show pending visits to both, marked not yet bookable.","Deciding whether to hold room."),
("Handing a visit back","Who should go instead, and why?","Reassign carries a suggestion. Decline carries nothing.","Keep the reason. Rank the next best people.","Agreeing who takes it."),
("Offering a gap","Is there anything near me?","The clinician may wait two hours or be sent far away. Some stop calling.","Match the gap in minutes, or say honestly there is nothing close.","Saying yes or no."),
("Asking for one more","Will you take this?","A call or message, often late, with little detail.","Prepare a complete ask. Show who has been asked lately.","The ask itself, when it is a favor."),
("Covering a call-out","Who must be seen today?","Everyone stops. Charts are opened one at a time.","Sort patients by clinical need. Show who is near.","Clinical sign-off, and the calls."),
]
page("2","Eight moments between scheduler and clinician","The first four are routine and can be made quiet. The last four are where the relationship is built or spent.",mt(SM,1),"gold")
def loop_svg():
    o=['<svg viewBox="0 0 960 236" class="fig">']
    rows=[(MAROON,"When the answer is slow",["A clinician has","a gap and calls in"],["Two hours pass, or","the visit is far away"],["Their day is set.","They lose the visit"],["Next time,","they don't call"],["The branch sees less","room than it has"]),
          (GREEN,"When the answer is fast",["A clinician has","a gap and calls in"],["A nearby visit, or an","honest no, in minutes"],["The gap is used,","or given back"],["Next time,","they call sooner"],["The branch sees","its real capacity"])]
    for q,(c,t,*st) in enumerate(rows):
        y=26+q*118
        o.append(f'<text x="2" y="{y-9}" style="fill:{c};font-size:13.5px;font-weight:600">{t}</text>')
        for i,l in enumerate(st):
            x=2+i*195
            o.append(f'<rect x="{x}" y="{y}" width="172" height="58" rx="4" fill="#fff" stroke="{c}" stroke-width="1.4"/>'+"".join(f'<text x="{x+86}" y="{y+25+k*17}" text-anchor="middle" style="font-size:12.4px">{z}</text>' for k,z in enumerate(l)))
            if i<4:o.append(f'<path d="M{x+173} {y+29}H{x+192}M{x+187} {y+25}L{x+192} {y+29}L{x+187} {y+33}" stroke="{c}" stroke-width="1.4" fill="none"/>')
        o.append(f'<path d="M868 {y+58}V{y+72}H88V{y+61}M84 {y+65}L88 {y+60}L92 {y+65}" stroke="{c}" stroke-width="1.2" stroke-dasharray="4 4" fill="none"/>')
    return "".join(o)+'</svg>'
page("2","Speed is how trust is built","Some clinicians have stopped offering their open time because the answer comes too slowly. The capacity is there, and nobody can see it. That is a trust problem before it is a feature.",
 loop_svg()+table(["What each side may believe","What is usually behind it","What the product can do"],[
 ["<b>Clinician:</b> “If I call, I'll be sent across town.”","It has happened before.","Show drive time first. Say “nothing close by” when that is true."],
 ["<b>Clinician:</b> “The system gave me this. It must be wrong.”","The same visit from a person would have been accepted.","Show the reason. Let the scheduler make the ask."],
 ["<b>Clinician:</b> “They always ask me.”","They said yes last time.","Show the scheduler recent asks, so they can choose someone else."],
 ["<b>Scheduler:</b> “They just don't want to help.”","There is often a reason, and the system never asks for it.","Capture the reason with the decline and show it."],
 ["<b>Scheduler:</b> “They have room.”","The drive, the notes and the pending visits are not on screen.","Show the full day, not the visit count."],
 ],[34,32,34],"el small"),"gold")
ask='<div class="phone gph"><div class="ph1">Asked by Dana, scheduler</div><div class="ph2">One more tomorrow?</div><div class="ph3">Routine wound visit, 2 to 4</div><div class="pr"><b>Where</b>12 minutes from your 1:00 visit</div><div class="pr"><b>Whole time</b>About 1 hr 10: drive 20, visit 40, note 10</div><div class="pr"><b>Why you</b>You are closest, and wound care is on your profile</div><div class="pr"><b>Your day after</b>Done by 4:15. Your hard stop is 5:00</div><div class="pr"><b>Reply by</b>4:00 today</div><div class="pb">Yes</div><div class="pb o">Yes, if…</div><div class="pb o">Not this time</div></div>'
page("2","The ask","Extra work is a favor the clinician chooses to give. A good ask makes it easy to say yes, and safe to say no. "+tag(P),
 '<div class="split"><div>'+table(["A good ask is","What the clinician hears","What the product prepares"],[
 ["<b>Specific</b>","The place, the kind of visit, the window.","The visit, without the scheduler looking it up."],
 ["<b>Sized honestly</b>","Drive, visit and note, added together.","Total time, and what it does to the rest of the day."],
 ["<b>Early</b>","Time to think, and a reply-by time.","A warning to the scheduler as the gap opens, not at 4:45."],
 ["<b>Explained</b>","Why me.","The reason in plain words."],
 ["<b>A trade, when it can be</b>","“I'll move your Thursday routine to the LPN.”","Visits that could move, and who could take them."],
 ["<b>Fair</b>","It isn't always me.","Recent asks, visible to the scheduler."],
 ["<b>Safe to refuse</b>","“No” ends it. No follow-up pressure.","One tap, an optional reason, and the next person."],
 ],[21,36,43],"el")+'<div class="box mt"><b>Three answers, not two</b><p>“Yes, if…” is often the most useful answer. It lets a clinician propose a trade, a different window or a different patient, and keeps the conversation going.</p></div></div><div>'+ask+'<p class="cap">An illustration of the content, not a screen design.</p></div></div>',"gold")
# ---------- agreement
def agree_svg():
    L = [("Clinical priorities","who needs to be seen first"),("The route","drive time, not distance"),("Working pattern","start, lunch, hard stop"),("Workload","visits, notes, phone calls"),("Skill and scope","what they can safely do")]
    R = [("Health today","pain, energy, medication"),("Daily life","dialysis, meals, rest"),("Other people","caregivers, family, visitors"),("Trust","what happened last time"),("Ways to be reached","phone, text, language")]
    T = [("Day","Which day, inside the ordered plan"),("Window","A range, never an exact time"),("Person","Who is coming"),("Purpose","Why this visit matters to them"),("Contact","How we reach each other if it changes")]
    o=['<svg viewBox="0 0 960 470" class="fig">']
    for i,(a,b) in enumerate(L):
        y=62+i*84
        o.append(f'<path d="M232 {y} C300 {y} 300 {62+i*84} 350 {62+i*84}" stroke="{BLUE}" stroke-width="1.4" fill="none"/><text x="222" y="{y-3}" text-anchor="end" class="el">{a}</text><text x="222" y="{y+14}" text-anchor="end" class="es">{b}</text>')
    for i,(a,b) in enumerate(R):
        y=62+i*84
        o.append(f'<path d="M728 {y} L610 {y}" stroke="{GREEN}" stroke-width="1.4"/><text x="738" y="{y-3}" class="el">{a}</text><text x="738" y="{y+14}" class="es">{b}</text>')
    for i,(a,b) in enumerate(T):
        y=62+i*84
        o.append(f'<rect x="350" y="{y-32}" width="260" height="64" rx="4" fill="#fff" stroke="{INK}" stroke-width="1.1"/><text x="480" y="{y-3}" text-anchor="middle" class="et">{a}</text><text x="480" y="{y+16}" text-anchor="middle" class="es">{b}</text>')
    o.append(f'<text x="222" y="14" text-anchor="end" class="eh" fill="{BLUE}">The clinician brings</text><text x="480" y="14" text-anchor="middle" class="eh">They settle five terms</text><text x="738" y="14" class="eh" fill="{GREEN}">The patient brings</text></svg>')
    return "".join(o)
page("3","A visit is an agreement","On a schedule, a visit looks like a slot. In the home it is an agreement between two people, and either one can break it. The product's job is to help them reach it, keep it, and repair it.",
 agree_svg()+'<p class="kick">If any one of the five is missing, the visit is at risk. A term nobody settled, or one that changed without the other person knowing, is how a good plan becomes a wasted trip.</p>')

page("3","What the patient and caregiver bring","The visit happens in their home, on their day, around their health. Many of their limits are real and unspoken until someone asks.",
 table(H,[
 ["<b>Health on the day</b>","Pain, fatigue, a bad night, a water pill. The same patient can be a different patient tomorrow.","S-31","Changes daily","Read"],
 ["<b>Standing commitments</b>","Dialysis, physician appointments, meals, worship.","S-27 S-32","Fixed","Assist"],
 ["<b>Time preferences</b>","“Not before ten.” Sometimes a preference, sometimes insulin or needing help to dress.","S-25 S-26","Depends on why","Assist"],
 ["<b>Caregiver availability</b>","Some visits only work with a daughter or spouse present. That is a second calendar, and it moves.","S-28 S-30","Fixed","Read"],
 ["<b>Memory and understanding</b>","A patient may agree and not remember. The caregiver may need to hold the plan.","S-29","Fixed","Read"],
 ["<b>Who decides</b>","Power of attorney, who may be told what, and who must not be called.","S-43* S-44*","Fixed","Control the block; a person resolves it"],
 ["<b>Who comes</b>","A familiar face. For some patients, continuity prevents decline. Language and gender can matter for personal care.","S-22 S-23 S-24","Varies by patient","Assist"],
 ["<b>How to reach them</b>","Phone, text or email. Hearing, language, no cell phone.","CO-05","Fixed","Assist"],
 ["<b>Trust</b>","Shaped by the last missed visit or broken promise. Low trust shows up as narrow windows and refusals.","—","Earned slowly","Protect it"],
 ],W5,"el"),"green")
# ---------- moments
MO=[
("First contact","Is the patient home, and who do we speak with?","A phone call is standard. It is not always made.","Show whether the call happened. Hold the visit until the patient is confirmed home. Capture decision-maker, caregiver, pets and appointments.","The welcome, and the judgment that the patient is ready."),
("First visit","Consent, limits, expectations.","Consents are signed. Preferences go into a free-text note.","Record consent by channel. Turn preferences into structured limits with a reason.","Explaining how visits work, and that times are ranges."),
("Planning the week","Which patients, which days.","The clinician does it alone, seeing seven days ahead.","Show the whole week, including pending visits. Mark what is date-bound. Group by drive time.","Clinical priority and the final order."),
("Booking the next visit","Day and window, face to face.","Happens when the clinician thinks of it.","Suggest two windows that fit the route while the clinician is still in the home. Record the answer.","Making the offer."),
("The day before","Is tomorrow still good?","The clinician calls each patient, often in the evening.","Send routine confirmations. Build a short call list for the rest. Put the first visit at the top.","Any call where the answer is “no” or “maybe.”"),
("On the way","When will you be here?","The clinician texts or calls, if there is time.","Send a notice with a range. If the day slips, propose new windows for everyone affected.","Approving changes before patients are told."),
]
MO2=[
("In the home","What did we learn?","It stays with the clinician.","Capture a new fact in a few taps. Apply it for every discipline.","Reading the situation."),
("Patient asks to change","A new window this week.","The patient phones the office or tells the clinician.","Offer only windows inside the rules. Show the request as open until someone answers.","Agreeing the new time."),
("Patient declines","Why, and is it clinical?","Handled by the clinician. The reason is rarely kept.","Hold the visit. Send the reason to the clinician. Flag possible health changes.","The conversation, and the clinical read."),
("Clinician cannot come","Who comes instead, and when?","The branch searches by phone and message. The patient may hear late.","Rank who is suitable and near. Set a time limit. Prompt a call to the patient early.","Asking a colleague. Telling the patient."),
("A visit is missed","Acknowledge it, rebook it, notify.","Documented by the clinician, then worked by the scheduler.","Start the 48-hour clock. Open a rebook inside the week.","The apology and the new promise."),
("Recertify or discharge","What happens next, and when do visits end?","Each discipline decides separately.","Show the recertification window early, and which disciplines are ending.","Preparing the patient for the change."),
]
page("3","Twelve moments: before the visit","Clinician and patient meet, or miss each other, at twelve points in an episode. The first six build the agreement.",mt(MO,1))
page("3","Twelve moments: during and after","The next six test it. This is where trust is won or lost, and where today's tools help least.",mt(MO2,7))

# ---------- conversation
card=f'''<div class="phone"><div class="ph1">Next to confirm</div><div class="ph2">Mrs. E.</div><div class="ph3">Second visit this week, due by Saturday</div>
<div class="pr"><b>Why it matters to her</b>Weight check before breakfast</div>
<div class="pr"><b>Windows that fit your route</b><span class="w on">Tue 8–10</span><span class="w">Tue 9–11</span></div>
<div class="pr"><b>Know before you call</b>Husband must be there. He is home all day. <i>Fixed, confirmed Dec 12</i></div>
<div class="pr"><b>What worked last time</b>Offering to be first of the day</div>
<div class="pb">Agreed</div><div class="pb o">Needs another time</div></div>'''
page("3","Landing a time","The first visit at 8 or 9 is the biggest lever a clinician has on the day. Strong clinicians land it with a pattern, and the product can prepare every part of it.",
 f'''<div class="split"><div>'''+table(["Step","What a strong clinician does","What the product prepares"],[
 ["<b>Reason</b>","Opens with one true sentence about the patient. “I want to check your weight before breakfast.”","The purpose of this visit in plain words."],
 ["<b>Window</b>","Names a range. Avoids “what time works for you?”","Two windows that fit the route, the limits and the order."],
 ["<b>Quiet</b>","Waits for the answer.","Nothing. Stay out of the way."],
 ["<b>Why</b>","If there is hesitation, asks what makes that time hard.","Known limits and their reasons. A fast way to add a new one."],
 ["<b>Close</b>","Repeats the day and window. The patient writes it down.","Saves the agreement and lines up the reminder."],
 ],[12,45,43],"el")+'''<h3 class="mt">Fixed or flexible?</h3><div class="cols c2 tight"><div class="box"><b>Build around it</b><p>Dialysis. A physician visit. A caregiver who must be there. Pain on waking. Help needed to dress.</p></div><div class="box"><b>Talk it through</b><p>“After lunch is better.” “Not Mondays.” “I'm not a morning person.” Ask why once. The answer may move it to the other box.</p></div></div></div>
<div>'''+card+'''<p class="cap">An illustration of the content, not a screen design.</p></div></div>''')
page("3","When the patient says no","A refusal is information first and a scheduling problem second. The same words can carry six different meanings, and each needs a different response.",
 table(["What is underneath","It may sound like","What the clinician does","What the product does"],[
 ["<b>Something is wrong</b>","“I'm too tired.” “It hurts too much.”","Asks whether today is different. Assesses first.","Pauses rebooking. Alerts a clinician. Never decides what it means."],
 ["<b>Low energy or motivation</b>","“I don't feel like PT today.”","Goes at the patient's pace and ties the visit to a goal they chose.","Shows the patient's own goal."],
 ["<b>Doesn't see the point</b>","“I'm doing fine.”","Asks what has improved. Talks about how long care is needed.","Shows progress and what is left in the plan."],
 ["<b>Too many people</b>","“Somebody's here every day.”","Offers to spread visits out.","Shows every discipline's visits this week, side by side."],
 ["<b>Privacy or embarrassment</b>","“I don't need help bathing.”","Asks what would make it more comfortable.","Keeps the preference for who comes and how."],
 ["<b>Life is happening</b>","“I have company.”","Offers another window this week.","Finds windows inside the ordered week."],
 ],[19,22,29,30],"el")+
 '''<div class="cols c2 mt"><div class="box"><b>When no means no</b><p>Patients have the right to refuse. The clinician asks why once, makes one real offer, and respects the answer. The product must support that ending as fully as it supports a rebook.</p></div>
 <div class="box"><b>When it keeps happening</b><p>Repeated refusals are rarely about the time. The product should bring the pattern to the clinical manager so the team can revisit goals and the plan of care.</p></div></div>''')

# ---------- where they connect
def lanes(title,sub,steps):
    L=[("Patient","g"),("Clinician","b"),("Scheduler","y")]
    out=f'<div class="lane"><h3>{title}</h3><p>{sub}</p><div class="lg">'
    for nm,k in L:
        out+=f'<div class="ln {k}">{nm}</div>'
        for who,t in steps: out+= f'<div class="lc {k}">{t}</div>' if who==k else '<div class="le"></div>'
    return out+'</div></div>'
page("4","One change, both relationships","A change on one side lands on the other within minutes. The product has to carry it across, or a person will have to. "+tag(P),
 lanes("A patient cancels the evening before","Today the clinician often absorbs the gap, and the branch never knows it was there.",[("g","Replies “no” to tomorrow at 10"),("b","Calls, hears why, agrees Thursday 9 to 11"),("b","Pulls a flexible visit forward, or offers the gap"),("y","Sees the gap and one match nearby"),("b","Accepts, and the day is whole"),("g","A second patient is seen sooner")])+
 lanes("A clinician calls out at 7 in the morning","Today everyone stops, and patients may not hear until late in the day.",[("b","Reports out, and flags who can't wait"),("y","Gets six patients, sorted by clinical need"),("y","Asks two nearby clinicians for the urgent ones"),("b","A colleague takes two, declines one"),("y","Asks again, with a time limit running"),("g","Each hears early who is coming, or the new day")])+
 '<p class="kick">The test for any design: when one person changes something, who else needs to know, and do they hear it from the product before they find out the hard way?</p>')
page("4","The rules around everyone","These rules apply however well the conversation goes. The product should know them, so nobody has to discover them mid-conversation.",
 table(["Rule","What it does to the conversation","Codes","Product"],[
 ["<b>Start of care: within 48 hours</b>","The first visit has little room to negotiate. Confirm the patient is home before anyone drives.","S-35","Control"],
 ["<b>Ordered frequency</b>","Visits are counted inside a Sunday–Saturday week. “Next week instead” may mean a missed visit this week.","S-01 S-03","Control"],
 ["<b>Date-bound visits</b>","OASIS visits, the recertification window (days 56 to 60), 30-day therapy reassessments and 14-day aide supervision cannot move freely.","S-02 S-36 S-37","Control"],
 ["<b>60-day certification period</b>","No visit can move past its end.","S-03","Control"],
 ["<b>Authorization</b>","Some visits cannot be promised yet. The clinician needs to know before offering a day.","S-45*","Assist"],
 ["<b>Missed-visit notice</b>","The physician is notified within 48 hours. The clock depends on the clinician's note.","S-39","Control"],
 ["<b>Consent to contact</b>","Text, email and family sharing are signed separately at the start-of-care visit. Before that, contact is by phone.","CO-05","Control"],
 ["<b>Automated calls</b>","Rules vary by state, and California is the strictest we have identified. Legal review is open.","CO-02","Hold for legal"],
 ["<b>Regional safety questions</b>","Some regions require set questions about the home before a visit.","S-47*","Control the prompt; a person asks"],
 ["<b>The calendar in the home</b>","A paper visit calendar is still required. Digital tools add to it and do not replace it.","—","Keep in step"],
 ],[23,54,11,12],"el"))

# ---------- states
def states():
    o=['<svg viewBox="0 0 960 300" class="fig"><defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="#1B211E"/></marker></defs>']
    main=[("Proposed","Clinician plans it",BLUE),("Offered","Patient is asked",BLUE),("Agreed","Patient says yes",GREEN),("Confirmed","Checked the day before",GREEN),("On the way","Notice sent",BLUE),("Completed","Visit delivered",INK)]
    for i,(a,b,c) in enumerate(main):
        x=4+i*162
        o.append(f'<rect x="{x}" y="28" width="138" height="62" rx="4" fill="{c}"/><text x="{x+69}" y="56" text-anchor="middle" class="sw">{a}</text><text x="{x+69}" y="75" text-anchor="middle" class="ss">{b}</text>')
        if i<5:o.append(f'<path d="M{x+139} 59H{x+160}" stroke="{INK}" stroke-width="1.3" marker-end="url(#a)"/>')
    side=[(166,"Change requested","Patient or clinician needs another time"),(409,"Refused","Patient declines this visit"),(652,"Needs coverage","Clinician cannot come")]
    for x,a,b in side:
        o.append(f'<rect x="{x}" y="156" width="222" height="58" rx="4" fill="#fff" stroke="{MAROON}" stroke-width="1.3"/><text x="{x+111}" y="181" text-anchor="middle" class="et" style="font-size:14px">{a}</text><text x="{x+111}" y="200" text-anchor="middle" class="es">{b}</text>')
    o.append(f'<path d="M166 110H790" stroke="{MAROON}" stroke-width="1.2" stroke-dasharray="4 4"/><text x="288" y="129" class="es" fill="{MAROON}">From any point after “Offered”</text>')
    for x in (277,520,763): o.append(f'<path d="M{x} 110V154" stroke="{MAROON}" stroke-width="1.2" stroke-dasharray="4 4" marker-end="url(#a)"/>')
    o.append(f'<path d="M277 214V244H235" stroke="{INK}" stroke-width="1.2" fill="none" marker-end="url(#a)"/><text x="228" y="240" text-anchor="end" class="es">Back to Offered, inside the</text><text x="228" y="256" text-anchor="end" class="es">same Sunday–Saturday week</text>')
    o.append(f'<path d="M763 214V244H740" stroke="{INK}" stroke-width="1.2" fill="none" marker-end="url(#a)"/><text x="733" y="240" text-anchor="end" class="es">Back to Offered,</text><text x="733" y="256" text-anchor="end" class="es">with a new clinician</text>')
    o.append(f'<path d="M520 214V262" stroke="{INK}" stroke-width="1.2" marker-end="url(#a)"/><rect x="420" y="264" width="200" height="32" rx="16" fill="{MAROON}"/><text x="520" y="285" text-anchor="middle" class="sw" style="font-size:12.5px">Missed: 48-hour notice</text></svg>')
    return "".join(o)
page("4","Life of an agreement",f"Today's system records a visit as assigned, accepted or missed. The states below show where the agreement stands with the patient. {tag(P)}",
 states()+table(["Today in HCHB","When the clinician uses it","In this model"],[
 ["<b>Accept</b>","The visit is on for tomorrow. Once accepted, the office cannot pull it back.","Confirmed. Keep patient agreement and clinician acceptance as two separate facts."],
 ["<b>Reschedule</b>","The clinician will still go, on another day.","Change requested, then back to Offered."],
 ["<b>Reassign</b>","Someone else should go, and the clinician recommends who.","Needs coverage, with a suggested person. Keep the suggestion; it is the best matching signal available."],
 ["<b>Decline</b>","The clinician cannot go and has no one to suggest.","Needs coverage, with a reason. HCHB does not record the reason today."],
 ["<b>Miss</b>","The visit will not happen.","Missed. The physician-notice clock starts."],
 ],[15,41,44],"el small"))

# ---------- decisions rights
d='<b class="d">Decides</b>'
page("5","Who decides","The product recommends and people accept. This table settles what that means, action by action.",
 '<div class="split w6"><div>'+table(["Action","Product","Clinician","Patient or caregiver","Scheduler","Clinical manager"],[
 ["Order of the clinician's day","Proposes",d,"","",""],
 ["Day and window of a routine visit","Proposes","Offers",d,"",""],
 ["Routine reminder","Sends","Can add a note","Opts in or out","",""],
 ["Moving a visit within the week","Checks the rules","Agrees","Agrees","",""],
 ["Moving a date-bound visit","Blocks","Raises it","","Works it",d],
 ["What a refusal means clinically","Flags",d,"Explains","","Supports"],
 ["Skipping a visit","Records","Advises",d,"Told","Told"],
 ["Who takes a start of care","Ranks","Accepts or declines","",d,"Settles conflicts"],
 ["LPN or assistant on a routine visit","Suggests by default",d+" (can opt out)","","",""],
 ["Taking an extra visit","Asks",d,"","Asks",""],
 ["Who covers a call-out","Ranks","Accepts or declines","Told early",d,"Decides clinical priority"],
 ["Visit frequency","Shows limits",d+"*","Has a say","","Reviews"],
 ],[24,14,17,17,12,16],"el dr small")+'<p class="cap">* With a physician order. The product never generates a frequency.</p></div><div class="never"><h3>The product must never</h3><ul><li>Cancel a visit because a patient tapped “no”</li><li>Tell a patient a time the clinician has not accepted</li><li>Treat a refusal as only a scheduling event</li><li>Use guilt, fear or false urgency with anyone</li><li>Assume a flexible clinician will say yes again</li><li>Move an accepted visit without a conversation</li><li>Rank named clinicians on declines or refusals</li><li>Contact someone on a channel they have not agreed to</li><li>Share one patient\'s situation with another</li></ul></div></div>')

# ---------- requirements pages
flat=[(g,r) for g,rows in REQ for r in rows]
def reqtable(groups):
    out='<table class="rq"><colgroup><col style="width:6%"><col style="width:41%"><col style="width:31%"><col style="width:12%"><col style="width:10%"></colgroup><thead><tr><th>ID</th><th>Requirement</th><th>How to test it</th><th>Status</th><th>Codes</th></tr></thead><tbody>'
    for gi in groups:
        g,rows=REQ[gi]; out+=f'<tr class="g"><td colspan="5">{g}</td></tr>'
        for i,t,x,te,pr,st,v,src in rows:
            out+=f'<tr><td class="id">{i}</td><td><b>{t}.</b> {x}</td><td>{te}</td><td>{tag(pr)}<br>{tag(st)}</td><td class="cd">{v}</td></tr>'
    return out+"</tbody></table>"
page("6","Requirements: the agreement and its limits","What the product must know and keep about every visit.",reqtable([0,1]))
page("6","Requirements: scheduler and clinician","One view of the week, and asks that are worth answering.",reqtable([2]))
page("6","Requirements: control and refusals","How people stay in charge, and what happens when someone says no.",reqtable([3,4]))
page("6","Requirements: confirming and changing","The day before, the day of, and every change in between.",reqtable([5]))
page("6","Requirements: permission and measurement","Who can be contacted, how, and what we learn from it.",reqtable([6,7])+
 '''<div class="cols c2 mt"><div class="box"><b>Two partners, one agreement</b><p>A patient does not know there are two products. Whichever one sends a message or moves a visit, both must hold the same answer. We expect the partners to agree on one owner for the agreement record, how quickly changes pass between them, and what each does when the other is down.</p></div>
 <div class="box"><b>Working beside HCHB</b><p>HCHB remains the system of record. Clinician devices sync to it in batches, so visit status can lag by hours or days. Tell us what you can read, what you can write back, and how you will show a status that may be stale.</p></div></div>''')

# ---------- walkthroughs
def walk(t,steps,ids): return f'<div class="wk"><h3>{t}</h3><ol>'+"".join(f"<li>{s}</li>" for s in steps)+f'</ol><p class="ids">{ids}</p></div>'
page("7","Walk-throughs: clinician and patient","Use these to test a design or run a demo. The patients are invented. Show us each one from end to end, across both products.",
 '<div class="cols c2 wkc">'+
 walk("“I don't feel like PT tomorrow”",["Mr. D. gets a text the day before and replies no.","The visit holds. His PT sees the reply and the goal he set: the porch steps.","The PT calls. He is sore, not hurt. They agree on a gentler visit, 9 to 11.","The product saves the new window, the reason and what helped."],ix("Routine confirmations are automatic","A “no” goes to a person","Record what is underneath","Windows, never exact times"))+
 walk("The daughter's hours changed",["An RN learns at the door that the daughter now leaves at 11.","She records it as fixed, with the reason, before she leaves.","The OT's Thursday afternoon visit is flagged. It needs the daughter present.","The OT is offered two morning windows and calls the daughter, who is the approved contact."],ix("Learn once, at the door","Limits carry their reason","Caregiver visits need a person","Know who decides"))+
 walk("The first visit runs long",["A wound needs 90 minutes instead of 40.","The clinician taps once to say the day has slipped.","The product proposes three new windows. One patient has dialysis at 1, so hers cannot move later.","The clinician swaps two visits, approves, and each patient is told on their own channel."],ix("Running late, one action","Fixed blocks, flexible informs","Recommend, then accept","Reach people their way"))+
 walk("“I'm just so tired today”",["Mrs. A. declines by text and says she is too tired and a bit dizzy.","The product pauses rebooking and alerts her nurse.","The nurse calls, hears it is new, and contacts the physician.","The visit goes ahead that day. The record shows why."],ix("Possible decline stops the rebook","A “no” goes to a person","A history of every change"))+'</div>')

page("7","Walk-throughs: scheduler and clinician","The same rules apply. Show the scheduler's view and the clinician's view side by side.",
 '<div class="cols c2 wkc">'+
 walk("“I've got 10:30 to noon open”",["A PT offers tomorrow's gap, with a location and a reply-by of 4.","The product finds one routine visit 9 minutes away and one 35 minutes away.","The scheduler sends the near one. The far one is not offered as if it were close.","The PT accepts. If nothing had fit, she would have been told by 4."],ix("Offer open time","Show the reason and the true size","The scheduler can make the ask"))+
 walk("Friday, 3 o'clock, a new start of care",["A referral lands in a full nurse's area.","The product shows two routes: a nurse with room 20 minutes away, or an LPN taking one of the local nurse's routine visits.","The scheduler sees the local nurse has taken the last three extras, and calls the other nurse first.","She says, “Yes, if I can go before noon.” The patient is offered 10 to 12."],ix("Spread the asks","Assistants by default","Recommend, then accept","Windows, never exact times"))+
 walk("The covering scheduler",["The regular scheduler is on vacation. Someone from another branch steps in.","Each clinician's hard stops, patterns and protected blocks are on record.","He tries to add a visit after a nurse's hard stop. The product doesn't offer it, and says why.","He sees who has accepted tomorrow's visits, and calls before moving one."],ix("Patterns belong to the clinician","Personal limits hold","Accepted means held","Both see the same week"))+
 walk("A 7 o'clock call-out",["A nurse is sick with six patients today. She flags an IV and a lab that can't wait.","The product sorts all six. The clinical manager approves the order.","Two nearby nurses are asked. One takes the IV, the other declines with a reason.","The time limit passes for one routine visit. The scheduler calls that patient by mid-morning."],ix("Call-outs start with clinical need","Declining is safe and useful","Coverage is told early"))+'</div>')

# ---------- decisions
page("8","What Compassus still has to decide","Please don't design past these. Where an answer affects your build, tell us which way you would lean and why.",
 table(["","Decision","Why it matters to the build","Owner"],[
 ["1","Which partner owns the agreement record, and which owns patient messaging?","Without one owner there will be two versions of the truth.","Compassus with both partners"],
 ["2","What may be automated by phone or text, by state, and before consents are signed?","Sets the limits for reminders now and the voice agent later.","Legal and compliance"],
 ["3","Can consent be captured before the start-of-care visit?","Until it is, the earliest contacts are phone only.","Legal and intake"],
 ["4","Is the 48-hour physician notice a regulation or a policy?","The product behaves the same. The wording must be right.","Compliance"],
 ["5","How long may a coverage search run before the patient is called?","Sets the timer in "+IDX["Coverage is told early"]+".","Clinical leadership"],
 ["6","When does a preference expire?","Sets the review date in "+IDX["Old facts get checked"]+".","Clinical leadership"],
 ["7","Will clinicians share live location?","Makes late notices more accurate. Carries a real trust cost.","Executive leadership"],
 ["8","What can a patient change without a person?","This draft says nothing beyond a request. That may be too cautious.","Clinical leadership"],
 ["9","Is Decline open to every clinician, without penalty?","Practice differs by branch. The reason data depends on it.","Clinical leadership"],
 ["10","How do pay type and labor agreements change extra-visit offers?","Union, salaried and hourly staff may need their own rules.","HR and labor relations"],
 ["11","Will branches commit to a reply time when a clinician offers open time?","The feature fails without it, however well it is built.","Branch leadership"],
 ["12","Can a clinician hand a visit straight to a supervised assistant?","HCHB blocks it today. We need to know what you can work around.","Compassus with both partners"],
 ],[4,40,37,19],"el small"))
page("8","How we will know it works","Most of these have no baseline today. Compassus will need to collect one before launch.",
 '<div class="split w5"><div>'+table(["Measure","What it tells us"],[
 ["<b>First-visit start time</b>","Whether clinicians are landing the start of the day"],
 ["<b>Visits agreed before the evening call</b>","Whether booking moved into the visit"],
 ["<b>Time to answer an offered gap</b>","Whether the branch is keeping its side"],
 ["<b>Offered gaps filled</b>","Whether hidden capacity is coming back"],
 ["<b>Spread of extra asks</b>","Whether the same few people carry the load"],
 ["<b>Evening minutes on calls</b>","Whether clinicians got time back"],
 ["<b>Declines kept or moved within the week</b>","Whether conversations are saving visits"],
 ["<b>Refusals with a real reason</b>","Whether we are learning anything"],
 ["<b>Arrived within the window</b>","Whether our promises hold"],
 ["<b>Missed visits and complaints</b>","Guardrail. If either rises, stop and look"],
 ["<b>Hard stops and time off overridden</b>","Guardrail. The target is none"],
 ],[45,55],"el")+'</div><div><h3>Terms</h3><dl><dt>HCHB</dt><dd>Homecare Homebase, the current system of record</dd><dt>OASIS</dt><dd>The required assessment at set points in care. Its visits are date-bound</dd><dt>Ordered frequency</dt><dd>How many visits per week the physician has ordered</dd><dt>Medicare week</dt><dd>Sunday through Saturday</dd><dt>Start of care</dt><dd>The admission visit that opens an episode</dd><dt>Recertification</dt><dd>The decision, in days 56 to 60, to continue care</dd><dt>Discipline</dt><dd>Nursing, physical, occupational or speech therapy, social work, or aide</dd><dt>LPN, PTA, COTA</dt><dd>Licensed practical nurse and therapy assistants. They do routine visits and are supervised by an RN, PT or OT</dd><dt>Call-out</dt><dd>A clinician is unexpectedly unable to work</dd></dl></div></div>')

CSS='''@page{size:11in 8.5in;margin:0}*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Inter,Helvetica,Arial,sans-serif;color:#1B211E;font-size:12.6px;line-height:1.45;background:#fff;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{width:11in;height:8.5in;position:relative;page-break-after:always;padding:.55in .65in .6in;overflow:hidden;background:#FBFBF8}
.page:last-child{page-break-after:auto}
.page h2{font-family:"Inter Display",Inter,sans-serif;font-weight:500;font-size:33px;letter-spacing:-.018em;line-height:1.1}
.sec{position:absolute;right:.65in;top:.55in;font-family:"Inter Display",Inter;font-weight:300;font-size:33px;line-height:1.1;color:#9aa39d}
.lead{font-size:14.5px;line-height:1.5;color:#46504b;max-width:7.9in;margin:9px 0 17px}
.foot{position:absolute;left:.65in;right:.65in;bottom:.3in;display:flex;justify-content:space-between;font-size:10px;color:#5A6560}
h3{font-size:13.5px;font-weight:650;margin:0 0 5px}p+h3,h3.mt{margin-top:16px}p+p{margin-top:7px}
.cols{display:grid;gap:30px}.c2{grid-template-columns:1fr 1fr}.c3{grid-template-columns:1fr 1fr 1fr}.tight{gap:14px}.mt{margin-top:16px}
.split{display:grid;grid-template-columns:1fr 2.55in;gap:32px}.split.w6{grid-template-columns:1fr 2.3in;gap:26px}.split.w5{grid-template-columns:1.25fr 1fr;gap:40px}
table{width:100%;border-collapse:collapse;table-layout:fixed}th{text-align:left;font-size:11px;font-weight:600;color:#5A6560;padding:0 12px 6px 0;border-bottom:1.4px solid #1B211E;vertical-align:bottom}
td{vertical-align:top;padding:7.5px 12px 7.5px 0;border-bottom:1px solid #DADDD6}th:last-child,td:last-child{padding-right:0}
.small td{padding-top:6px;padding-bottom:6px}.blue th{border-color:#2E599D}.green th{border-color:#4E8A5B}.blue .sec{color:#2E599D}.green .sec{color:#4E8A5B}
.mo td{padding-top:9px;padding-bottom:9px}.num{font-family:"Inter Display",Inter;font-size:20px;font-weight:400;color:#8a938d;line-height:1}
.rq td{padding:5.6px 12px 5.6px 0;font-size:11.6px;line-height:1.33}.rq .g td{font-weight:650;font-size:12.6px;padding-top:11px;border-bottom:1px solid #9aa39d}.rq .id{font-weight:600;white-space:nowrap}.rq .cd{font-size:10.6px;color:#5A6560}
.tag{display:inline-block;font-size:10px;font-weight:600;line-height:1.5;padding:0 6px;border-radius:3px;border:1px solid;white-space:nowrap;margin-bottom:2px}.must{background:#1B211E;color:#fff;border-color:#1B211E}.should{color:#1B211E;border-color:#1B211E}.conf{color:#33663F;border-color:#8DB597;background:#EEF5EF}.prop{color:#7A5F06;border-color:#D8BF62;background:#FBF6E2}
.box{border:1px solid #C9CCC5;border-radius:4px;padding:11px 14px;background:#fff}.box p{margin-top:3px}
.toc{position:absolute;left:.65in;right:.65in;bottom:.8in;display:grid;grid-template-columns:repeat(8,1fr);gap:10px;border-top:1.4px solid #1B211E;padding-top:12px}.toc b{display:block;font-family:"Inter Display";font-weight:300;font-size:26px;line-height:1.1}.toc span{font-size:11.5px;color:#46504b}
.fig{width:100%;display:block;margin:2px 0 12px}.fig text{font-family:Inter;fill:#1B211E}.fig .el{font-size:14px;font-weight:600}.fig .es{font-size:11.6px;fill:#5A6560}.fig .et{font-size:17px;font-weight:600}.fig .eh{font-size:13px;font-weight:600}.fig .sw{fill:#fff;font-size:14.5px;font-weight:600}.fig .ss{fill:#fff;font-size:11px}
.kick{font-size:14px;line-height:1.5;max-width:8in}.cap{font-size:10.8px;color:#5A6560;margin-top:7px}
.phone{border:1.4px solid #1B211E;border-radius:20px;padding:20px 17px 17px;background:#fff}.ph1{font-size:11px;color:#5A6560}.ph2{font-family:"Inter Display";font-size:25px;font-weight:500;line-height:1.2}.ph3{font-size:11.6px;color:#46504b;margin-bottom:9px}.pr{border-top:1px solid #DADDD6;padding:8px 0;font-size:12px}.pr b{display:block;font-size:10.8px;color:#2E599D}.pr i{color:#5A6560;font-style:normal;font-size:10.8px;display:block}.w{display:inline-block;border:1px solid #2E599D;color:#2E599D;border-radius:4px;padding:3px 9px;margin:4px 6px 0 0;font-weight:600}.w.on{background:#2E599D;color:#fff}.pb{background:#4E8A5B;background:#3F7A4C;color:#fff;text-align:center;border-radius:6px;padding:8px;font-weight:600;margin-top:6px}.pb.o{background:#fff;color:#1B211E;border:1px solid #1B211E}
.dr .d{color:#fff;background:#1B211E;border-radius:3px;padding:1px 6px;font-size:11px}.never ul{list-style:none}.never li{padding:8px 0;border-bottom:1px solid #DDCBCB;line-height:1.4}.never h3{color:#792E2E;border-bottom:1.4px solid #792E2E;padding-bottom:6px;margin:0}
.wkc{gap:20px 26px}.wk{background:#fff;border:1px solid #C9CCC5;border-radius:4px;padding:15px 18px}.wk h3{font-family:"Inter Display";font-size:17.5px;font-weight:600;margin-bottom:7px}.wk ol{padding-left:17px}.wk li{margin-bottom:4px}.ids{font-size:10.8px;color:#5A6560;margin-top:7px}
.nw{white-space:nowrap}dl{font-size:12px}dt{font-weight:650;margin-top:7px}dd{color:#46504b}
.cover{background:#10161A;color:#fff;padding:0}.art{position:absolute;inset:0;width:100%;height:100%}.ctop,.cfoot{position:absolute;left:.65in;right:.65in;display:flex;justify-content:space-between;font-size:12px}.ctop{top:.55in;font-weight:600}.cfoot{bottom:.5in;color:#C9D0CC}.cbody{position:absolute;left:.65in;bottom:1.15in}.cbody h1{font-family:"Inter Display",Inter;font-weight:500;font-size:70px;line-height:1;letter-spacing:-.028em;text-shadow:0 0 26px #10161A,0 0 14px #10161A}.cbody p{font-size:17px;line-height:1.45;margin-top:20px;max-width:4.6in;color:#E4E8E5;text-shadow:0 0 12px #10161A,0 0 6px #10161A}
.gold th{border-color:#C6A01F}.gold .sec{color:#A88514}.gph .pr b{color:#806308}
.lane{margin-bottom:17px}.lane h3{font-size:15.5px;margin-bottom:1px}.lane p{color:#46504b}.lg{display:grid;grid-template-columns:.85in repeat(6,1fr);gap:5px 9px;margin-top:8px}.ln{font-weight:600;font-size:12px;align-self:center}.lc{border-radius:4px;padding:7px 9px;color:#fff;font-size:11.6px;line-height:1.35;min-height:45px;display:flex;align-items:center}.lc.g{background:#3F7A4C}.lc.b{background:#2E599D}.lc.y{background:#C6A01F;color:#1B211E}.le{border-top:1px solid #C9CCC5;align-self:center}
.rq td{padding-top:5px!important;padding-bottom:5px!important}
'''
body=cover
for k,(s,t,l,b,c) in enumerate(pages,2):
    body+=f'<section class="page {c}"><div class="sec">{s}</div><h2>{t}</h2><p class="lead">{l}</p><div class="flow">{b}</div><div class="foot"><span>Two Relationships, One Visit · {VER} · Confidential</span><span>{k}</span></div></section>'
html=f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Two Relationships, One Visit</title><style>{CSS}</style></head><body>{body}</body></html>'
import re
html=re.sub(r'(?<![\w#-])((?:SH|CO|IX|S|C)-\d\d\*?)',r'<span class="nw">\1</span>',html)
(HERE/"scheduling-dynamics.html").write_text(html)

tr=["# Scheduling Dynamics Reference: requirement source trace","","> **INTERNAL. Do not send to partners.** Generated by `_scheduling-dynamics.gen.py`.","> Shows where each IX requirement in the partner reference comes from.","","| ID | Requirement | Priority | Status | Internal source |","|---|---|---|---|---|"]
tr+=[f"| {r[0]} | {r[1]} | {r[4]} | {r[5]} | {r[7]} |" for g,rows in REQ for r in rows]
tr+=["","## Left out of the partner copy on purpose","","Finance figures and headcount, vendor scoring, session quotes and names, the incident behind the regional safety script, union case detail, and the clinician and patient archetype labels.",""]
(HERE/"scheduling-dynamics-trace.md").write_text("\n".join(tr))

JS='''const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1056,height:816}});
await p.goto('file://%s');await p.evaluate(()=>document.fonts.ready);
const r=await p.evaluate(()=>[...document.querySelectorAll('.page')].slice(1).map((e,i)=>{const f=e.querySelector('.foot').getBoundingClientRect().top;const t=e.querySelector('.toc');const kids=[...e.querySelectorAll('.flow>*:not(.toc)')];const m=Math.max(...kids.map(k=>k.getBoundingClientRect().bottom));return [i+2,Math.round((t?t.getBoundingClientRect().top:f)-m)]}));
console.log('space above footer px:',JSON.stringify(r));if(r.some(x=>x[1]<4))console.log('OVERFLOW');
await p.pdf({path:'%s',width:'11in',height:'8.5in',printBackground:true,tagged:true,outline:true});await b.close()})()'''%(HERE/"scheduling-dynamics.html",HERE/"Scheduling-Dynamics-Reference.pdf")
q=subprocess.run(['node','-e',JS],capture_output=True,text=True)
print(TOTAL,'requirements\n'+q.stdout+q.stderr)
