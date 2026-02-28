export const generateMockAnalysis = () => {
    return [
        {
            id: 1,
            type: 'email',
            sender: 'hr@company.com',
            subject: 'Action Required: Update Direct Deposit',
            date: 'Oct 24, 2023',
            status: 'urgent',
            deadline: 'Oct 26, 2023',
            category: 'Action Required',
            summary: 'Please update your direct deposit information in the new HR portal before the next billing cycle.',
        },
        {
            id: 2,
            type: 'email',
            sender: 'design-team@company.com',
            subject: 'Figma Assets for Q4 Campaign',
            date: 'Oct 23, 2023',
            status: 'completed',
            category: 'Update',
            summary: 'All requested design assets have been uploaded to the shared drive.',
        },
        {
            id: 3,
            type: 'email',
            sender: 'client-support@vendor.com',
            subject: 'Ticket #49281 - Pending Review',
            date: 'Oct 24, 2023',
            status: 'pending',
            category: 'Pending',
            summary: 'The support ticket regarding server latency is currently under review by our engineering team.',
        },
        {
            id: 4,
            type: 'document',
            sender: 'Legal Dept',
            subject: 'Revised NDA Form',
            date: 'Oct 22, 2023',
            status: 'unread',
            category: 'Update',
            summary: 'A new non-disclosure agreement template is available for use with incoming contractors.',
        }
    ];
};

export const getSummaryStats = (data) => {
    const urgent = data.filter(item => item.status === 'urgent').length;
    const pending = data.filter(item => item.status === 'pending').length;
    const completed = data.filter(item => item.status === 'completed').length;
    const unread = data.filter(item => item.status === 'unread').length;

    return {
        total: data.length,
        urgent,
        pending,
        completed,
        unread,
        actionItems: urgent + pending
    };
};
