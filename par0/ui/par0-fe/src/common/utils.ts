export const titleCase = (str: string, sep: string = ' '): string => {
  if (!str) return '';
  // console.log(str.toLowerCase().split(/[ _-]/));
  return str
    .toLowerCase()
    .split(/[ _-]/)
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(sep);
};

export const randomRangeInt = (min: number, max: number): number => {
  return Math.floor(Math.random() * (max - min + 1) + min);
};

export const validateEmail = (email: string): boolean => {
  const emailRegex: RegExp = /^[\w!#$%&'*+/=?`{|}~^-]+(?:\.[\w!#$%&'*+/=?`{|}~^-]+)*@[^-](?:[A-Z0-9-]+\.)+[A-Z]{2,6}$/i;
  return emailRegex.test(email || '');
}

export const validatePhone = (phone: string): boolean => {
  if (phone != '') {
    const re = /^[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}$/im;
    const phoneTest = re.test(String(phone).toLowerCase());
    return phoneTest;
  }
  return false;
}

export const validatePassword = (password: string): string => {
  if (!password) {
    return 'Password is required';
  }

  if (password.length < 8) {
    return 'Password must be at least 8 characters long';
  }

  if (!/[a-z]/.test(password)) {
    return 'Password must contain at least one lowercase letter';
  }

  if (!/[A-Z]/.test(password)) {
    return 'Password must contain at least one uppercase letter';
  }

  if (!/\d/.test(password)) {
    return 'Password must contain at least one number';
  }

  if (!/[!@#$%^&*()_+\-=[\]{};':"\\|,.<>/?]/.test(password)) {
    return 'Password must contain at least one special character';
  }

  return '';
};


export const focusNextInput = (event: Event): boolean => {
  const currentInput = event.target as HTMLInputElement;
  const allInputs = document.querySelectorAll('input, button, select, textarea');

  const currentIndex = Array.from(allInputs).indexOf(currentInput);

  if (currentIndex < allInputs.length - 1) {
    const nextInput = allInputs[currentIndex + 1] as HTMLInputElement;
    nextInput.focus();
  }
  return false;
};

export const statesList = ['Alabama', 'Alaska', 'Arizona', 'Arkansas', 'California', 'Colorado', 'Connecticut', 'Delaware', 'Florida', 'Georgia', 'Hawaii', 'Idaho', 'Illinois', 'Indiana', 'Iowa', 'Kansas', 'Kentucky', 'Louisiana', 'Maine', 'Maryland', 'Massachusetts', 'Michigan', 'Minnesota', 'Mississippi', 'Missouri', 'Montana', 'Nebraska', 'Nevada', 'New Hampshire', 'New Jersey', 'New Mexico', 'New York', 'North Carolina', 'North Dakota', 'Ohio', 'Oklahoma', 'Oregon', 'Pennsylvania', 'Rhode Island', 'South Carolina', 'South Dakota', 'Tennessee', 'Texas', 'Utah', 'Vermont', 'Virginia', 'Washington', 'West Virginia', 'Wisconsin', 'Wyoming'];

export const statesDictList = [{
  'nm': 'Alabama',
  'abbrev': 'AL'
}, {'nm': 'Alaska', 'abbrev': 'AK'}, {
  'nm': 'Arizona',
  'abbrev': 'AZ'
}, {'nm': 'Arkansas', 'abbrev': 'AR'}, {
  'nm': 'California',
  'abbrev': 'CA'
}, {'nm': 'Colorado', 'abbrev': 'CO'}, {
  'nm': 'Connecticut',
  'abbrev': 'CT'
}, {'nm': 'Delaware', 'abbrev': 'DE'}, {
  'nm': 'Florida',
  'abbrev': 'FL'
}, {'nm': 'Georgia', 'abbrev': 'GA'}, {
  'nm': 'Hawaii',
  'abbrev': 'HI'
}, {'nm': 'Idaho', 'abbrev': 'ID'}, {
  'nm': 'Illinois',
  'abbrev': 'IL'
}, {'nm': 'Indiana', 'abbrev': 'IN'}, {
  'nm': 'Iowa',
  'abbrev': 'IA'
}, {'nm': 'Kansas', 'abbrev': 'KS'}, {
  'nm': 'Kentucky',
  'abbrev': 'KY'
}, {'nm': 'Louisiana', 'abbrev': 'LA'}, {
  'nm': 'Maine',
  'abbrev': 'ME'
}, {'nm': 'Maryland', 'abbrev': 'MD'}, {
  'nm': 'Massachusetts',
  'abbrev': 'MA'
}, {'nm': 'Michigan', 'abbrev': 'MI'}, {
  'nm': 'Minnesota',
  'abbrev': 'MN'
}, {'nm': 'Mississippi', 'abbrev': 'MS'}, {
  'nm': 'Missouri',
  'abbrev': 'MO'
}, {'nm': 'Montana', 'abbrev': 'MT'}, {
  'nm': 'Nebraska',
  'abbrev': 'NE'
}, {'nm': 'Nevada', 'abbrev': 'NV'}, {
  'nm': 'New Hampshire',
  'abbrev': 'NH'
}, {'nm': 'New Jersey', 'abbrev': 'NJ'}, {
  'nm': 'New Mexico',
  'abbrev': 'NM'
}, {'nm': 'New York', 'abbrev': 'NY'}, {
  'nm': 'North Carolina',
  'abbrev': 'NC'
}, {'nm': 'North Dakota', 'abbrev': 'ND'}, {
  'nm': 'Ohio',
  'abbrev': 'OH'
}, {'nm': 'Oklahoma', 'abbrev': 'OK'}, {
  'nm': 'Oregon',
  'abbrev': 'OR'
}, {'nm': 'Pennsylvania', 'abbrev': 'PA'}, {
  'nm': 'Rhode Island',
  'abbrev': 'RI'
}, {'nm': 'South Carolina', 'abbrev': 'SC'}, {
  'nm': 'South Dakota',
  'abbrev': 'SD'
}, {'nm': 'Tennessee', 'abbrev': 'TN'}, {
  'nm': 'Texas',
  'abbrev': 'TX'
}, {'nm': 'Utah', 'abbrev': 'UT'}, {
  'nm': 'Vermont',
  'abbrev': 'VT'
}, {'nm': 'Virginia', 'abbrev': 'VA'}, {
  'nm': 'Washington',
  'abbrev': 'WA'
}, {'nm': 'West Virginia', 'abbrev': 'WV'}, {
  'nm': 'Wisconsin',
  'abbrev': 'WI'
}, {'nm': 'Wyoming', 'abbrev': 'WY'}];

export const isLocal: boolean = (import.meta.env.VITE_IS_LOCAL || '').toLowerCase().trim() === 'true';
