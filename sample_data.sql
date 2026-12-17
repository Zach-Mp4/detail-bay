-- Sample salespeople (skip these if you already added some; then fix the salesperson_id values below)
INSERT INTO salesperson (name, email) VALUES
  ('Mike Reynolds', 'mike@example.com'),
  ('Sarah Kim',     'sarah@example.com'),
  ('Dave Ortiz',    'dave@example.com');

-- Completed details spread over the past week
INSERT INTO detail_request
  (stock_number, model, salesperson_id, customer, detail_type, due_time, notes, status, created_at, completed_at)
VALUES
  ('320101', 'F-150 XLT',     1, 'J. Smith',    'Clean For Delivery', datetime('now','localtime','-2 hours'),  'Customer picking up at 3',  'Done', datetime('now','localtime','-5 hours'),            datetime('now','localtime','-3 hours')),
  ('320102', 'Escape SE',     2, 'L. Nguyen',   'Clean For Lot',      datetime('now','localtime','-1 hours'),  NULL,                        'Done', datetime('now','localtime','-4 hours'),            datetime('now','localtime','-1 hours')),
  ('320103', 'Bronco Sport',  3, 'Loaner Pool', 'Loaner',             datetime('now','localtime','-1 day'),    'Vacuum pet hair',           'Done', datetime('now','localtime','-1 day','-4 hours'),   datetime('now','localtime','-1 day','-2 hours')),
  ('320104', 'Explorer ST',   1, 'R. Patel',    'Clean For Delivery', datetime('now','localtime','-1 day'),    NULL,                        'Done', datetime('now','localtime','-1 day','-6 hours'),   datetime('now','localtime','-1 day','-1 hours')),
  ('320105', 'Maverick',      2, 'T. Brooks',   'Clean For Delivery', datetime('now','localtime','-2 days'),   'Remove dealer stickers',    'Done', datetime('now','localtime','-2 days','-3 hours'),  datetime('now','localtime','-2 days','-30 minutes')),
  ('320106', 'Mustang GT',    3, 'A. Garcia',   'Clean For Lot',      datetime('now','localtime','-3 days'),   NULL,                        'Done', datetime('now','localtime','-3 days','-5 hours'),  datetime('now','localtime','-3 days','-2 hours')),
  ('320107', 'Edge ST-Line',  1, 'Loaner Pool', 'Loaner',             datetime('now','localtime','-5 days'),   NULL,                        'Done', datetime('now','localtime','-5 days','-2 hours'),  datetime('now','localtime','-5 days','-1 hours')),
  ('320108', 'Ranger Lariat', 2, 'K. Moore',    'Clean For Delivery', datetime('now','localtime','-7 days'),   'Full interior shampoo',     'Done', datetime('now','localtime','-7 days','-6 hours'),  datetime('now','localtime','-7 days','-1 hours'));

-- Open details for the board: overdue, later today, tomorrow, and next week
INSERT INTO detail_request
  (stock_number, model, salesperson_id, customer, detail_type, due_time, notes, status, created_at)
VALUES
  ('320109', 'F-250 Lariat',  3, 'B. Lee',      'Clean For Delivery', datetime('now','localtime','-1 hours'),  'Overdue test',              'Requested', datetime('now','localtime','-3 hours')),
  ('320110', 'Expedition',    1, 'M. Davis',    'Clean For Delivery', datetime('now','localtime','+3 hours'),  NULL,                        'Requested', datetime('now','localtime','-1 hours')),
  ('320111', 'Escape ST',     2, 'Loaner Pool', 'Loaner',             datetime('now','localtime','+1 day'),    NULL,                        'Requested', datetime('now','localtime')),
  ('320112', 'Bronco Raptor', 3, 'S. Wilson',   'Clean For Lot',      datetime('now','localtime','+6 days'),   'Long note to test truncation on the board so it does not push the table off the page', 'Requested', datetime('now','localtime'));
