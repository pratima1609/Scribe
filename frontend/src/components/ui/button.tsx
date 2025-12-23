import * as React from "react";
import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";

import { cn } from "@/lib/utils";

const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2.5 whitespace-nowrap rounded-xl text-lg font-semibold ring-offset-background focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50 [&_svg]:pointer-events-none [&_svg]:size-5 [&_svg]:shrink-0 cursor-pointer select-none",
  {
    variants: {
      variant: {
        default: [
          "bg-primary text-primary-foreground",
          "hover:bg-primary-hover hover:shadow-medium hover:-translate-y-0.5",
          "active:translate-y-0 active:shadow-soft active:scale-[0.98]",
          "transition-all duration-250 ease-out",
        ].join(" "),
        destructive: [
          "bg-destructive text-destructive-foreground",
          "hover:bg-destructive-hover hover:shadow-medium hover:-translate-y-0.5",
          "active:translate-y-0 active:shadow-soft active:scale-[0.98]",
          "transition-all duration-250 ease-out",
        ].join(" "),
        outline: [
          "border-2 border-border bg-background text-foreground",
          "hover:border-primary/50 hover:bg-accent hover:text-accent-foreground hover:shadow-soft hover:-translate-y-0.5",
          "active:translate-y-0 active:scale-[0.98]",
          "transition-all duration-250 ease-out",
        ].join(" "),
        secondary: [
          "bg-secondary text-secondary-foreground",
          "hover:bg-secondary-hover hover:shadow-soft hover:-translate-y-0.5",
          "active:translate-y-0 active:scale-[0.98]",
          "transition-all duration-250 ease-out",
        ].join(" "),
        ghost: [
          "text-foreground",
          "hover:bg-accent hover:text-accent-foreground",
          "transition-all duration-200 ease-out",
        ].join(" "),
        link: [
          "text-primary underline-offset-4 decoration-2",
          "hover:underline hover:text-primary/80",
          "transition-all duration-200 ease-out",
        ].join(" "),
        emergency: [
          "bg-destructive text-destructive-foreground border-2 border-destructive/30",
          "hover:bg-destructive-hover hover:shadow-large hover:-translate-y-1",
          "active:translate-y-0 active:scale-[0.98]",
          "transition-all duration-250 ease-out",
        ].join(" "),
        success: [
          "bg-success text-success-foreground",
          "hover:bg-success-hover hover:shadow-success-glow hover:-translate-y-0.5",
          "active:translate-y-0 active:scale-[0.98]",
          "transition-all duration-250 ease-out",
        ].join(" "),
        calm: [
          "bg-primary/10 text-primary border-2 border-primary/20",
          "hover:bg-primary/15 hover:border-primary/40 hover:shadow-soft hover:-translate-y-0.5",
          "active:translate-y-0 active:scale-[0.98]",
          "transition-all duration-250 ease-out",
        ].join(" "),
      },
      size: {
        default: "min-h-[52px] px-7 py-3.5",
        sm: "min-h-[44px] rounded-lg px-5 py-2.5 text-base",
        lg: "min-h-[60px] rounded-xl px-9 py-4 text-xl",
        xl: "min-h-[68px] rounded-2xl px-12 py-5 text-xl font-bold",
        icon: "h-12 w-12 rounded-xl",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
    },
  },
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  asChild?: boolean;
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, asChild = false, ...props }, ref) => {
    const Comp = asChild ? Slot : "button";
    return <Comp className={cn(buttonVariants({ variant, size, className }))} ref={ref} {...props} />;
  },
);
Button.displayName = "Button";

export { Button, buttonVariants };
