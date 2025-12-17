'use client'

import { LoanJourneyStep } from '@/lib/types'
import { Check, Circle } from 'lucide-react'
import { motion } from 'framer-motion'

interface SidebarProps {
  customerName: string
  journeySteps: LoanJourneyStep[]
}

export default function Sidebar({ customerName, journeySteps }: SidebarProps) {
  return (
    <div className="hidden lg:flex flex-col w-64 border-r bg-card h-full">
      <div className="p-6 border-b">
        <h2 className="text-lg font-semibold mb-1">Customer</h2>
        <p className="text-sm text-muted-foreground">{customerName}</p>
      </div>
      
      <div className="flex-1 overflow-y-auto p-6">
        <h3 className="text-sm font-semibold mb-4 text-muted-foreground uppercase tracking-wide">
          Loan Journey
        </h3>
        <div className="space-y-4">
          {journeySteps.map((step, index) => (
            <JourneyStepItem
              key={step.id}
              step={step}
              index={index}
              isLast={index === journeySteps.length - 1}
            />
          ))}
        </div>
      </div>
    </div>
  )
}

function JourneyStepItem({
  step,
  index,
  isLast,
}: {
  step: LoanJourneyStep
  index: number
  isLast: boolean
}) {
  const isCompleted = step.status === 'completed'
  const isActive = step.status === 'active'

  return (
    <motion.div
      initial={{ opacity: 0, x: -20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: index * 0.1 }}
      className="relative"
    >
      {!isLast && (
        <div
          className={`absolute left-4 top-8 w-0.5 h-full ${
            isCompleted ? 'bg-primary' : 'bg-muted'
          }`}
        />
      )}
      
      <div className="flex items-start gap-3">
        <div
          className={`relative z-10 flex items-center justify-center w-8 h-8 rounded-full border-2 ${
            isCompleted
              ? 'bg-primary border-primary text-primary-foreground'
              : isActive
              ? 'bg-primary/10 border-primary text-primary'
              : 'bg-background border-muted text-muted-foreground'
          }`}
        >
          {isCompleted ? (
            <Check className="w-4 h-4" />
          ) : (
            <Circle className="w-4 h-4 fill-current" />
          )}
        </div>
        
        <div className="flex-1 pt-1">
          <p
            className={`text-sm font-medium ${
              isActive ? 'text-primary' : isCompleted ? 'text-foreground' : 'text-muted-foreground'
            }`}
          >
            {step.label}
          </p>
          {step.description && (
            <p className="text-xs text-muted-foreground mt-1">
              {step.description}
            </p>
          )}
        </div>
      </div>
    </motion.div>
  )
}

