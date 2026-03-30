from typing import List, Literal, TypedDict, Union


class SalesSummary(TypedDict):
    sales: int
    country: str
    product_codes: List[str]


LeadState = Literal[
    "new",
    "in-progress",
    "rejected",
    "approved",
]

InvoiceTermType = Literal["day", "week", "month"]

InvoiceViewerKeys = Literal[
    "id", "rk", "principalId", "viewerName", "connectionId", "invoiceId"
]


class LeadViewer(TypedDict):
    id: str  # Hash key
    rk: str  # Range key
    principalId: str
    viewerName: str
    connectionId: str
    # invoiceId: str


class LeadTask(TypedDict):
    id: str  # Hash key
    rk: str  # Range key
    createDt: str
    state: str
    title: str
    desc: str
    startDt: str
    dueDt: str
    assignee: str


class LeadLogEntry(TypedDict):
    id: str  # Hash key
    rk: str  # Range key
    userId: str
    userName: str
    body: str


InvoiceCommentKeys = Literal["id", "rk", "principalId", "authorName", "text"]


class Address(TypedDict):
    apn: str
    county: str
    street1: str
    street2: str
    city: str
    state: str
    zipcode: str


class PhysicalAddress(Address):
    sameAsMailing: bool
    numBedrooms: int
    numBathrooms: int
    numRooms: int
    lotSize: int
    numUnits: int
    stories: int
    livingSqFt: int
    pool: str  # type of pool if there is a pool
    yearBuilt: int
    style: str
    propertyType: str
    garageType: str
    garageCapacity: int
    fireplace: bool
    zoning: str


class MortgageAddress(PhysicalAddress):
    fipsCode: int
    lotNum: str
    block: str
    tract: str
    subdivision: str
    censusTract: str
    thomasGuideGrid: str
    thomasGuidePage: int
    assessedImprovedVal: int
    assessedLandVal: int
    assessedYear: int
    marketYear: int
    currentTaxYear: int
    currentYearTaxAmt: float
    homesteadExempt: bool
    marketImproveVal: int
    marketLandVal: int
    taxExemptions: List[str]
    taxRateArea: str
    totalValAssessed: int
    marketValAssessed: int
    delinquentTaxes: bool
    delinquentTaxYear: int


class Loan(TypedDict):
    index: int  # used to order a list of loans
    lender: str  # name of Lender
    lnAmt: int
    lnTyp: str  # mortgage, auto, signature
    interestRt: float  # Interest rate of loan


class MortgageLoan(Loan):
    financing: str  # Fixed, adjustable, variable
    mortgageTyp: str  # conventional, VA, fha, assumed from seller, heloc reverse mortgage
    recordingDt: str


class PropertyMortgage(TypedDict):
    id: str
    rk: str
    active: bool  # Working on new mortgage for Lead for this property flag
    addr: MortgageAddress
    salePrice: float
    saleRecordingDt: str
    saleContractDt: str
    saleType: str
    saleDocNum: str
    saleBlockNum: int
    salePageNum: int
    foreclosure: bool
    combinedOrigLtv: float
    currentLtv: float
    mloans: List[MortgageLoan]


class Lead(TypedDict):
    id: str  # Hash key
    rk: str  # Range key
    state: LeadState
    createDt: str
    version: int
    firstName: str
    lastName: str
    age: str  # List because first name can be two people
    ethnicity: str  # List because Lead can be two people
    gender: str  # List...
    income: str
    maritalStatus: str
    childrenPresent: bool
    email: str
    phone: str
    phnTyp: str
    occupation: str
    addr: PhysicalAddress
    mailAddr: Address
    mortgages: List[PropertyMortgage]  # Mortgages
    # loans: List[Loan]  # Loans that aren't mortgages (cars, signature, etc)
    tasks: List[LeadTask]  # Moving this to mortage or loan it's associated with
    # debtConsol: dict  # Debt consolidation
    logs: List[dict]  # Lead log
    viewers: List[dict]  # List of viewers


class Attachment(TypedDict):
    id: str  # Hash key
    rk: str  # Range key
    createDt: str
    key: str
    name: str


LeadDbItems = Union[
    Lead, LeadViewer, LeadLogEntry, Attachment
]
