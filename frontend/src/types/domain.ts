export type UserRole =
  | "platform_admin"
  | "finance_reviewer"
  | "compliance_reviewer"
  | "hotel_admin"
  | "hotel_staff"
  | "member";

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
