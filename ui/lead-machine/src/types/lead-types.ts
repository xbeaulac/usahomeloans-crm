// States
//
export type LeadState =
  | 'unconfirmed'
  | 'new'
  | 'assigned'
  | 'in-progress'
  | 'rejected'
  | 'approved';

export const LeadStateList: LeadState[] = [
  'unconfirmed',
  'new',
  'assigned',
  'in-progress',
  'rejected',
  'approved'
];

export const LeadStateToColor: Record<LeadState, string> = {
  unconfirmed: 'bg-yellow-100 border-yellow-200 text-yellow-500 dark:bg-yellow-900 dark:border-yellow-800',
  // new-bank-entered: new unverified lead added by bank. Add verified as a separate state attribute.
  new: 'bg-orange-100 border-orange-200 text-orange-500 dark:bg-orange-900 dark:border-orange-800',
  assigned: 'bg-pink-100 border-pink-200 text-pink-500 dark:bg-pink-900 dark:border-pink-800',
  'in-progress': 'bg-violet-100 border-violet-200 text-violet-500 dark:bg-violet-900 dark:border-violet-800 dark:text-violet-400 dark:text-opacity-90',
  // suspended: Underwriter requires more info to make underwriting decision
  // denied: Bank denied to give loan to borrower
  rejected: 'bg-red-100 border-red-200 text-red-500 dark:bg-red-900 dark:border-red-800',
  approved: 'bg-green-100 border-green-200 text-green-600 dark:bg-green-900 dark:border-green-800'
};

export const LeadStateToText: Record<LeadState, string> = {
  unconfirmed: 'Unconfirmed',
  new: 'New',
  assigned: 'Assigned',
  'in-progress': 'In Progress',
  rejected: 'Rejected',
  approved: 'Approved'
};


export type LeadStateKeys = keyof LeadState;


export interface IUser {
  active?: boolean; // is the user logged in now
  disabled: boolean;
  disabled_reason: string;
  email: string;
  email_verified: string;
  failed_logins: number;
  family_name: string;
  force_pw_change: boolean;
  given_name: string;
  id: string;
  last_login: number;
  last_pw_change: number;
  mfa_secret_sent: number;
  mfa_status: string;
  mfa_type: string;
  middle_name: string;
  name: string;
  nickname: string;
  picture: string;
  pw_reset_sent: number;
  source: string; // source of the user. ie PAR0
  type: string;
  updated_at: number;
  username: string; // same as email
}

export interface IUserMsg {
  op: 'add' | 'update' | 'delete';
}

export interface ILeadViewerMsg {
  op: 'add' | 'update' | 'delete';
  principalId: string;
  viewerName: string;
  connectionId: string;
  id: string;
}

export interface ILeadViewer {
  viewerName: string;
  connectionId: string;
  principalId: string;
}

export interface IAddress {
  apn?: string;
  county?: string;
  street1: string;
  street2?: string;
  city: string;
  state: string;
  zipcode: string;
}

export type TaskState =
  | 'To Do'
  | 'In Progress'
  | 'Done';

export const TaskStateList: TaskState[] = [
  'To Do',
  'In Progress',
  'Done'
];

export const TaskStateToColor: Record<TaskState, string> = {
  'To Do': 'bg-orange-100 border-orange-200 text-orange-500 dark:bg-orange-900 dark:border-orange-800',
  'In Progress': 'bg-violet-100 border-violet-200 text-violet-500 dark:bg-violet-900 dark:border-violet-800 dark:text-violet-400 dark:text-opacity-90',
  Done: 'bg-green-100 border-green-200 text-green-600 dark:bg-green-900 dark:border-green-800'
};

export interface ITask {
  id: string; // Hash key
  rk: string; // Range key
  createDt: Date;
  state: TaskState;
  title: string;
  desc: string;
  startDt?: Date | string | null;
  dueDt?: Date | string | null;
  assignee?: string;
}

export interface ILogEntry {
  id: string; // Hash key
  rk: string; // Range key
  op?: 'add' | 'update' | 'delete';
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
  addr?: IAddress;  // Address of Contact
  mailAddr?: IAddress;  // Mailing Address of Contact
  createDt: string;
  version: number;
  tasks: ITask[];
  logs: ILogEntry[];
  viewers: ILeadViewer[];
  mortgages?: any[];
}

export const blankLead = {
  id: '',
  rk: '',
  state: 'new',
  firstName: '',
  lastName: '',
  email: '',
  phone: '',
  createDt: '',
  version: 0,
  tasks: [],
  logs: [],
  viewers: [],
  mortgages: []
} as ILead;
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


export type LeadKey = keyof ILead;
