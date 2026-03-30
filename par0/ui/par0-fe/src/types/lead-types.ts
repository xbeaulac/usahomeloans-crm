// States
//
export type LeadState =
  | "unconfirmed"
  | "new"
  | "assigned"
  | "in-progress"
  | "rejected"
  | "approved";

export const LeadStateList: LeadState[] = [
  "unconfirmed",
  "new",
  "assigned",
  "in-progress",
  "rejected",
  "approved"
];

export const LeadStateToColor: Record<LeadState, string> = {
  unconfirmed: "bg-yellow-500",
  // new-bank-entered: new unverified lead added by bank. Add verified as a separate state attribute.
  new: "bg-orange-500",
  assigned: "bg-pink-500",
  "in-progress": "bg-violet-500",
  // suspended: Underwriter requires more info to make underwriting decision
  // denied: Bank denied to give loan to borrower
  rejected: "bg-red-500",
  approved: "bg-green-500"
};

export const LeadStateToText: Record<LeadState, string> = {
  unconfirmed: "Unconfirmed",
  new: "New",
  assigned: "Assigned",
  "in-progress": "In Progress",
  rejected: "Rejected",
  approved: "Approved"
};


export type LeadStateKeys = keyof LeadState;

export interface IAddress {
  street1: string;
  street2?: string;
  city: string;
  state: string;
  zipcode: string;
}

export type TaskState =
  | "New"
  | "In-Progress"
  | "Done";

export const TaskStateList: TaskState[] = [
  "New",
  "In-Progress",
  "Done"
];

export const TaskStateToColor: Record<TaskState, string> = {
  New: "bg-orange-500",
  "In-Progress": "bg-violet-500",
  Done: "bg-green-500"
};

export interface ITask {
  id: string; // Hash key
  rk: string; // Range key
  createDt: Date;
  state: TaskState;
  title: string;
  desc: string;
  dueDt?: Date;
  assignee?: string;
}

export interface ILogEntry {
  id: string; // Hash key
  rk: string; // Range key
  userid: string; // User Id who created the log entry. Can be a real userid or "system".
  userName: string; // First and Last name of user that created the entry for easy display
  body: string; // Body of the entry
}

export interface ILead {
  id: string; // Hash key
  rk: string; // Range key
  state: LeadState;
  firstName: string;
  lastName: string;
  email: string;
  phone: string;
  lienAmount?: number; // Amount Contact owes on their property now
  loanAmount?: number; // Loan amount Contact wants
  address?: IAddress;  // Address of property for Loan
  createDt: string;
  version: number;
  tasks: ITask[];
  logs: ITask[];
}

// export interface ILoan {
//   id: string; // Hash key
//   rk: string; // Range key
//   status: LoanStatus;
//   person: IPerson;
//   address?: IAddress;
//   loanAmount: number;
//   // projectedClosingDt: string;
//   createDt: string;
//   version: number;
// }


export const blankLead = {
  id: "",
  rk: "",
  state: "new",
  firstName: "",
  lastName: "",
  createDt: "",
  version: 0
} as ILead;

export type LeadKey = keyof ILead;
