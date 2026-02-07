class Calculator {
    constructor(previousOperandTextElement, currentOperandTextElement) {
        this.previousOperandTextElement = previousOperandTextElement;
        this.currentOperandTextElement = currentOperandTextElement;
        this.clear();
    }

    clear() {
        this.currentOperand = '0';
        this.previousOperand = '';
        this.operation = undefined;
    }

    delete() {
        if (this.currentOperand === '0') return;
        this.currentOperand = this.currentOperand.toString().slice(0, -1);
        if (this.currentOperand === '' || this.currentOperand === '-') {
            this.currentOperand = '0';
        }
    }

    appendNumber(number) {
        if (number === '.' && this.currentOperand.includes('.')) return;
        if (this.currentOperand === '0' && number !== '.') {
            this.currentOperand = number.toString();
        } else {
            this.currentOperand = this.currentOperand.toString() + number.toString();
        }
    }

    chooseOperation(operation) {
        if (this.currentOperand === '') return;
        if (this.previousOperand !== '') {
            this.compute();
        }
        this.operation = operation;
        this.previousOperand = this.currentOperand;
        this.currentOperand = '0'; // Ready for next input
    }

    compute() {
        let computation;
        const prev = parseFloat(this.previousOperand);
        const current = parseFloat(this.currentOperand);
        if (isNaN(prev) || isNaN(current)) return;
        
        switch (this.operation) {
            case '+':
                computation = prev + current;
                break;
            case '-':
                computation = prev - current;
                break;
            case '*':
            case '×':
                computation = prev * current;
                break;
            case '÷':
            case '/':
                if (current === 0) {
                    alert("Cannot divide by zero");
                    return;
                }
                computation = prev / current;
                break;
            case '%':
                // Modulo or percentage? Standard simple calculators usually treat % as percentage logic 
                // but let's do modulo for this standard implementation or act as percentage of?
                // Actually typical simple calc UI handles % as "divide by 100".
                // Let's implement as "divide by 100" immediate action if we want iOS style, 
                // OR as an operator like 5 % 2 = 1.
                // Given the layout (Op button), let's treat it as an operator (Modulo). 
                // BUT, often % is immediately applied to current number. 
                // Let's stick to standard math operator for now: Modulo. 
                // Wait, typically users expect percentage. Let's do: val / 100.
                computation = prev / 100; // This is if it was unary. 
                // If it is binary (like 50 + 10%), that is complex.
                // Let's implement Modulo for simplicity in this "Standard" layout.
                computation = prev % current;
                break;
            default:
                return;
        }
        this.currentOperand = computation;
        this.operation = undefined;
        this.previousOperand = '';
    }
    
    // Immediate percentage action (iOS style) - unused for now in binary op flow
    applyPercentage() {
        const current = parseFloat(this.currentOperand);
        if (isNaN(current)) return;
        this.currentOperand = current / 100;
    }

    getDisplayNumber(number) {
        const stringNumber = number.toString();
        const integerDigits = parseFloat(stringNumber.split('.')[0]);
        const decimalDigits = stringNumber.split('.')[1];
        let integerDisplay;
        if (isNaN(integerDigits)) {
            integerDisplay = '';
        } else {
            integerDisplay = integerDigits.toLocaleString('en', { maximumFractionDigits: 0 });
        }
        if (decimalDigits != null) {
            return `${integerDisplay}.${decimalDigits}`;
        } else {
            return integerDisplay;
        }
    }

    updateDisplay() {
        this.currentOperandTextElement.innerText = this.getDisplayNumber(this.currentOperand);
        if (this.operation != null) {
            this.previousOperandTextElement.innerText = 
                `${this.getDisplayNumber(this.previousOperand)} ${this.operation}`;
        } else {
            this.previousOperandTextElement.innerText = '';
        }
    }
}

// DOM Elements
const numberButtons = document.querySelectorAll('[data-number]');
const operationButtons = document.querySelectorAll('[data-operation]');
const equalsButton = document.querySelector('[data-action="calculate"]');
const deleteButton = document.querySelector('[data-action="delete"]');
const allClearButton = document.querySelector('[data-action="clear"]');
const previousOperandTextElement = document.getElementById('previous-operand');
const currentOperandTextElement = document.getElementById('current-operand');

const calculator = new Calculator(previousOperandTextElement, currentOperandTextElement);

// Event Listeners for Click
numberButtons.forEach(button => {
    button.addEventListener('click', () => {
        calculator.appendNumber(button.getAttribute('data-number'));
        calculator.updateDisplay();
    });
});

operationButtons.forEach(button => {
    button.addEventListener('click', () => {
        if (button.getAttribute('data-operation') === '%') {
             // Handle % as unary /100 for current operand immediately? 
             // Or as binary operator?
             // The HTML has it as "op". Let's stick to the class logic.
             // If we want iOS behavior: % converts current number to percentage (divide by 100).
             // Let's do that as a special case here, overriding the binary op behavior.
             calculator.applyPercentage();
             calculator.updateDisplay();
             return;
        }
        calculator.chooseOperation(button.getAttribute('data-operation'));
        calculator.updateDisplay();
    });
});

equalsButton.addEventListener('click', button => {
    calculator.compute();
    calculator.updateDisplay();
});

allClearButton.addEventListener('click', button => {
    calculator.clear();
    calculator.updateDisplay();
});

deleteButton.addEventListener('click', button => {
    calculator.delete();
    calculator.updateDisplay();
});

// Keyboard Support
document.addEventListener('keydown', event => {
    let key = event.key;
    
    // Map nice symbols
    if (key === 'Enter') key = '=';
    if (key === 'Backspace') key = 'Delete';
    if (key === 'Escape') key = 'Clear';
    if (key === '/') event.preventDefault(); // Prevent quick find in firefox

    if ((key >= 0 && key <= 9) || key === '.') {
        calculator.appendNumber(key);
        calculator.updateDisplay();
    }
    if (key === '+' || key === '-' || key === '*' || key === '/') {
        calculator.chooseOperation(key);
        calculator.updateDisplay();
    }
    if (key === '=' || key === 'Enter') {
        calculator.compute();
        calculator.updateDisplay();
    }
    if (key === 'Backspace') {
        calculator.delete();
        calculator.updateDisplay();
    }
    if (key === 'Clear' || key === 'Escape') {
        calculator.clear();
        calculator.updateDisplay();
    }
    if (key === '%') {
        calculator.applyPercentage();
        calculator.updateDisplay();
    }
});
