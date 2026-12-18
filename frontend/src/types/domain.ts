export type UserRole =
  | "platform_admin"
  | "finance_reviewer"
  | "compliance_reviewer"
  | "hotel_admin"
  | "hotel_staff"
  | "member";

export type HotelStatus =
  | "applied"
  | "under_review"
  | "correction_required"
  | "approved"
  | "rejected"
  | "suspended";

export type VerificationStatus = "pending" | "verified" | "rejected" | "expired";

export interface MemberAccessStatus {
  membership_code: string | null;
  payment_status: string | null;
  exchange_active: boolean;
  display_message: string;
}

export interface DestinationCategory {
  slug: string;
  name: string;
  group: string;
}

export interface PlatformConfig {
  key: string;
  value: string;
  decision_ref: string | null;
  is_finalized: boolean;
  description: string | null;
}

export interface ApprovalReadiness {
  is_ready: boolean;
  rooms_ok: boolean;
  group_ok: boolean;
  affidavit_accepted: boolean;
  verified_mandatory_docs: number;
  required_mandatory_docs: number;
  training_nominees_count: number;
  missing_items: string[];
}

export interface HotelQueueItem {
  id: string;
  trading_name: string;
  legal_entity_name: string;
  city: string | null;
  state: string | null;
  total_guest_rooms: number;
  declared_total_hotels: number;
  status: HotelStatus;
  readiness: ApprovalReadiness;
}

export interface HotelDocument {
  id: string;
  hotel_id: string;
  document_type: string;
  storage_key: string;
  verification_status: VerificationStatus;
  reviewer_notes: string | null;
  expiry_date: string | null;
}

export interface HotelLicence {
  id: string;
  property_id: string;
  licence_type: string;
  licence_number: string;
  issuer: string | null;
  expiry_date: string | null;
  status: VerificationStatus;
}

export interface TrainingRecord {
  id: string;
  hotel_id: string;
  nominee_name: string;
  nominee_contact: string;
  fee_paid: boolean;
  completed: boolean;
}

export interface RoomType {
  id: string;
  property_id: string;
  name: string;
  standard_occupancy: number;
  included_facilities: string | null;
  excluded_services: string | null;
}

export interface HotelDossier {
  hotel: {
    id: string;
    trading_name: string;
    legal_entity_name: string;
    status: HotelStatus;
    affidavit_accepted: boolean;
  };
  group: {
    id: string;
    group_name: string;
    primary_owner_name: string;
    owner_pan: string | null;
    declared_total_hotels: number;
  };
  property: {
    id: string;
    property_name: string;
    address: string;
    city: string;
    state: string;
    total_guest_rooms: number;
    is_listed: boolean;
  } | null;
  documents: HotelDocument[];
  licences: HotelLicence[];
  training_nominees: TrainingRecord[];
  room_types: RoomType[];
  category_slugs: string[];
  readiness: ApprovalReadiness;
}
