# UML Diagrams (Mermaid)

Paste any code block into https://mermaid.live to see the picture, or open this file in VS Code with the
"Markdown Preview Mermaid Support" extension. Take screenshots for your college report.

---
## 1. Activity Diagram: Student Profile Creation
Shows the steps from registration until the profile is complete.
```mermaid
flowchart TD
    A([Start]) --> B[Open Student Registration page]
    B --> C[Fill username, name, email, phone, passout year, domain, password]
    C --> D{Form valid?}
    D -- No --> C
    D -- Yes --> E[Save user and empty profile - status Registered]
    E --> F[Admin reviews registration]
    F --> G{Approved?}
    G -- No --> H[Registration rejected and removed] --> Z([End])
    G -- Yes --> I[Student logs in]
    I --> J[Open Create / Update Profile]
    J --> K[Enter qualification, skills, projects, links, photo, resume PDF]
    K --> L{Files and fields valid?}
    L -- No --> K
    L -- Yes --> M[Profile saved] --> Z
```

## 2. Activity Diagram: Student Job Application
```mermaid
flowchart TD
    A([Start]) --> B[Student logs in]
    B --> C[View available jobs]
    C --> D[Open job details]
    D --> E{Eligible? domain, year, percentage}
    E -- No --> F[Show not eligible message] --> Z([End])
    E -- Yes --> G{Resume uploaded and not opted out?}
    G -- No --> H[Ask student to fix profile] --> Z
    G -- Yes --> I{Already applied?}
    I -- Yes --> J[Show already applied] --> Z
    I -- No --> K[Create Application - status Applied]
    K --> L[Student sees status in My Applications] --> Z
```

## 3. Activity Diagram: Student Selection Process
```mermaid
flowchart TD
    A([Application Applied]) --> B[Admin checks application - Under Process]
    B --> C[Company shortlists - Shortlisted]
    C --> D[Admin schedules interview - date, time, location]
    D --> E[Status: Interview Scheduled + notification]
    E --> F[Student attends interview]
    F --> G{Company decision}
    G -- Selected --> H[Status: Selected]
    H --> I[Placement record created, student marked Placed]
    I --> J[Dashboard statistics updated] --> Z([End])
```

## 4. Activity Diagram: Student Rejection Process
```mermaid
flowchart TD
    A([Application in process]) --> B{Company / Admin decision}
    B -- Not shortlisted --> C[Status: Rejected]
    B -- Failed interview --> C
    C --> D[Comments / feedback saved]
    D --> E[Student gets notification]
    E --> F[Student can apply to other jobs] --> Z([End])
```

## 5. Admin Activity Diagram
```mermaid
flowchart TD
    A([Admin login]) --> B[Dashboard]
    B --> C[Approve / reject registrations]
    B --> D[Manage students]
    B --> E[Manage companies]
    B --> F[Add job requirements]
    F --> G[Eligible students notified]
    B --> H[View applications and update status]
    H --> I[Schedule interviews]
    B --> J[Company visits and hiring history]
    B --> K[Send notifications]
    B --> L[Generate reports / CSV]
    L --> M([Logout])
```

## 6. Sequence Diagram: Apply for a Job
```mermaid
sequenceDiagram
    actor S as Student
    participant W as Django View
    participant DB as MySQL
    actor A as Admin
    actor C as Company
    S->>W: Register
    W->>DB: Save user (not approved)
    A->>W: Approve student
    W->>DB: is_approved = True
    C->>W: Post job
    W->>DB: Save job
    W->>DB: Notify eligible students
    S->>W: View jobs and click Apply
    W->>DB: Check eligibility, create Application
    W-->>S: Applied successfully
    C->>W: Shortlist student
    A->>W: Schedule interview
    W->>DB: Save interview, notify student
    C->>W: Mark Selected
    W->>DB: Save PlacementRecord
    W-->>S: Notification: Selected
```

## 7. Flow Diagram (Overall System)
```mermaid
flowchart LR
    R[Student registers] --> AP[Admin approves]
    AP --> J[Admin / Company adds job]
    J --> N[Eligible students notified]
    N --> V[Student views jobs]
    V --> D{Apply or Opt out}
    D -- Apply --> CH[Admin checks applications]
    D -- Opt out --> OO[Opted Out]
    CH --> SL[Company shortlists]
    SL --> IN[Interview scheduled]
    IN --> RS{Result}
    RS -- Selected --> PH[Placement history]
    RS -- Rejected --> RJ[Rejected]
    PH --> DB[Dashboard statistics]
    RJ --> DB
```

## 8. Class Diagram
```mermaid
classDiagram
    class User {
        +username
        +email
        +phone
        +role
        +is_approved
    }
    class StudentProfile {
        +address
        +qualification
        +percentage
        +passout_year
        +domain
        +skills
        +experience
        +hobbies
        +certifications
        +projects
        +linkedin
        +github
        +portfolio
        +photo
        +resume
        +status
        +is_placed
    }
    class Company {
        +name
        +location
        +domain
        +head_office
        +phone
        +branches
        +email
        +linkedin
    }
    class Job {
        +position
        +domain
        +qualification
        +package
        +location
        +contract_type
        +required_skills
        +experience
        +min_percentage
        +eligible_passout_year
        +last_date
    }
    class Application {
        +status
        +comments
        +applied_at
    }
    class Interview {
        +date
        +time
        +location
        +mode
    }
    class Notification {
        +message
        +is_read
    }
    class PlacementRecord {
        +package
        +position
        +placed_on
    }
    class CompanyVisit {
        +visit_date
        +purpose
        +notes
        +photo
    }
    User "1" -- "0..1" StudentProfile
    User "1" -- "0..1" Company
    Company "1" -- "*" Job
    Company "1" -- "*" CompanyVisit
    StudentProfile "1" -- "*" Application
    Job "1" -- "*" Application
    Application "1" -- "*" Interview
    User "1" -- "*" Notification
    StudentProfile "1" -- "*" PlacementRecord
    Company "1" -- "*" PlacementRecord
```

## 9. Use Case Diagram
```mermaid
flowchart LR
    S((Student))
    C((Company))
    A((Admin))
    subgraph System[Placement System]
        U1[Register / Login]
        U2[Manage profile and resume]
        U3[View and apply for jobs]
        U4[Opt out]
        U5[View status, interviews, history]
        U6[Manage company profile]
        U7[Post jobs and eligibility]
        U8[View applications, update hiring status]
        U9[Upload visit photos]
        U10[Approve registrations]
        U11[Manage students and companies]
        U12[Filter eligible students]
        U13[Schedule interviews]
        U14[Send notifications]
        U15[Reports and dashboard]
    end
    S --- U1 & U2 & U3 & U4 & U5
    C --- U1 & U6 & U7 & U8 & U9
    A --- U1 & U10 & U11 & U12 & U13 & U14 & U15 & U7
```

## 10. State Diagram: Application / Student Status
```mermaid
stateDiagram-v2
    [*] --> Registered
    Registered --> Approved: Admin approves
    Registered --> [*]: Admin rejects
    Approved --> OptedOut: Student opts out
    OptedOut --> Approved: Student opts in
    Approved --> Applied: Student applies
    Applied --> UnderProcess: Admin checks
    UnderProcess --> Shortlisted: Company shortlists
    UnderProcess --> Rejected
    Shortlisted --> InterviewScheduled: Interview booked
    Shortlisted --> Rejected
    InterviewScheduled --> Selected
    InterviewScheduled --> Rejected
    Selected --> [*]
    Rejected --> [*]
```
