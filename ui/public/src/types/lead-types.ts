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
  'approved',
];

export const LeadStateToColor: Record<LeadState, string> = {
  unconfirmed: 'bg-yellow-500',
  new: 'bg-orange-500',
  assigned: 'bg-pink-500',
  'in-progress': 'bg-violet-500',
  rejected: 'bg-red-500',
  approved: 'bg-green-500',
};

export const LeadStateToText: Record<LeadState, string> = {
  unconfirmed: 'Unconfirmed',
  new: 'New',
  assigned: 'Assigned',
  'in-progress': 'In Progress',
  rejected: 'Rejected',
  approved: 'Approved',
};


export type LeadStateKeys = keyof LeadState;

export interface IAddress {
  street1: string;
  street2?: string;
  city: string;
  state: string;
  zipcode: string;
}

export interface ILead {
  id: string; // Hash key
  rk: string; // Range key
  state: LeadState;
  firstName: string;
  lastName: string;
  email: string;
  phone: string;
  loanAmount?: number;
  address?: IAddress;
  createDt: string;
  version: number;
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
  id: '',
  rk: '',
  state: 'new',
  firstName: '',
  lastName: '',
  createDt: '',
  version: 0
} as ILead;

export type PfaKey = keyof ILead;
