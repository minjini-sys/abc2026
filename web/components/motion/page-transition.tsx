"use client";

import { AnimatePresence, motion } from "framer-motion";
import type { ReactNode } from "react";

/** 단계 전환용 래퍼. 원래 방향(다음=오른쪽에서, 이전=왼쪽에서)을 direction으로 받는다. */
export function StepTransition({
  stepKey,
  direction = 1,
  children,
}: {
  stepKey: string;
  direction?: 1 | -1;
  children: ReactNode;
}) {
  return (
    <AnimatePresence mode="wait" initial={false} custom={direction}>
      <motion.div
        key={stepKey}
        custom={direction}
        initial={{ opacity: 0, x: 24 * direction }}
        animate={{ opacity: 1, x: 0 }}
        exit={{ opacity: 0, x: -24 * direction }}
        transition={{ duration: 0.3, ease: "easeOut" }}
      >
        {children}
      </motion.div>
    </AnimatePresence>
  );
}
