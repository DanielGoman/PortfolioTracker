import React from 'react';
import DatePicker from 'react-datepicker';

import 'react-datepicker/dist/react-datepicker.css';

export interface DatePickerFieldProps {
  id?: string;
  label: string;
  value: Date;
  onChange: (d: Date) => void;
  disabled?: boolean;
}

/** Styled calendar picker (replaces native `type="date"`). */
const DatePickerField: React.FC<DatePickerFieldProps> = ({
  id,
  label,
  value,
  onChange,
  disabled = false,
}) => {
  return (
    <div className="form-group date-picker-field">
      <label htmlFor={id}>{label}</label>
      <DatePicker
        id={id}
        selected={value}
        onChange={(d: Date | null) => d && onChange(d)}
        dateFormat="dd MMM yyyy"
        disabled={disabled}
        className="date-picker-input"
        calendarClassName="pt-datepicker-calendar"
        popperClassName="pt-datepicker-popper"
        wrapperClassName="date-picker-wrapper"
        showPopperArrow={false}
        showYearDropdown
        scrollableYearDropdown
        yearDropdownItemNumber={100}
      />
    </div>
  );
};

export default DatePickerField;
