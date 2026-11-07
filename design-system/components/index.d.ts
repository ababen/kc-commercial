import type { ReactNode } from "react";

/** Primary (navy), secondary (navy outline), brass (the one CTA per screen), quiet (text link). */
export interface ButtonProps {
  variant?: "primary" | "secondary" | "brass" | "quiet";
  size?: "md" | "sm";
  href?: string;
  type?: "button" | "submit";
  disabled?: boolean;
  onClick?: () => void;
  className?: string;
  children: ReactNode;
}

/** Auction status vocabulary, in this order: upcoming, live, contract (Under contract), sold, withdrawn. */
export interface StatusChipProps {
  status: "upcoming" | "live" | "contract" | "sold" | "withdrawn";
  /** Override the label; default is the vocabulary word. */
  children?: ReactNode;
  className?: string;
}

export interface SectionHeaderProps {
  /** Uppercase kicker above the title, e.g. "UPCOMING AUCTION" or the door name. */
  eyebrow?: string;
  eyebrowTone?: "muted" | "brass";
  title: string;
  /** xl = hero (one per site), lg = page title, md = section heading. */
  size?: "xl" | "lg" | "md";
  lead?: string;
  as?: "h1" | "h2" | "h3";
  className?: string;
}

export interface AuctionCardAction { label: string; href?: string; onClick?: () => void; variant?: ButtonProps["variant"]; }

export interface AuctionCardProps {
  title: string;
  href?: string;
  image?: string;
  imageAlt?: string;
  /** e.g. "MARTIN COUNTY · COMMERCIAL" */
  eyebrow?: string;
  /** e.g. "16,000 SF specialty · 1001 S Kanner Hwy, Stuart" */
  meta?: string;
  status?: StatusChipProps["status"];
  /** "Thursday, Nov 20, 2026, 11:00 a.m. ET" — shown as "Auction …" unless sold. */
  date?: string;
  soldDate?: string;
  /** Approved terms only, e.g. "10% buyer's premium · $25,000 deposit". Omit when not approved. */
  terms?: string;
  primaryAction?: AuctionCardAction;
  secondaryAction?: AuctionCardAction;
  className?: string;
}

export interface TermsRow { label: string; value?: string; note?: string; /** Styles the row in signal. */ deadline?: boolean; }

export interface TermsTableProps {
  caption?: string;
  /** Rows with an empty value are omitted, never shown as TBD. */
  rows: TermsRow[];
  /** Disclosure under the table. */
  note?: string;
  className?: string;
}

export interface InquiryFormValues { name: string; email: string; phone: string; role: string; message: string; }

export interface InquiryFormProps {
  title?: string;
  roles?: string[];
  defaultRole?: string;
  messageLabel?: string;
  messagePlaceholder?: string;
  buttonLabel?: string;
  buttonVariant?: ButtonProps["variant"];
  consentText?: string;
  successText?: string;
  /** Called with validated values; the consumer posts to the CRM. */
  onSubmit?: (values: InquiryFormValues) => void;
  className?: string;
}

export interface SiteHeaderDoor { key: string; label: string; href: string; }

export interface SiteHeaderProps {
  /** Which door this page belongs to. */
  active?: "brokerage" | "auctions" | "benefit" | string;
  doors?: SiteHeaderDoor[];
  homeHref?: string;
  phone?: string;
  cta?: { label: string; href: string; variant?: ButtonProps["variant"] };
  className?: string;
}

export declare const DanielRE: {
  Button: (p: ButtonProps) => JSX.Element;
  StatusChip: (p: StatusChipProps) => JSX.Element;
  SectionHeader: (p: SectionHeaderProps) => JSX.Element;
  AuctionCard: (p: AuctionCardProps) => JSX.Element;
  TermsTable: (p: TermsTableProps) => JSX.Element;
  InquiryForm: (p: InquiryFormProps) => JSX.Element;
  SiteHeader: (p: SiteHeaderProps) => JSX.Element;
};
