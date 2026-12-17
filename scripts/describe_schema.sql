-- Lists the columns and indexes of the contract tables, to compare the two API variants.
select table_name || '.' || column_name || ' ' || data_type
    || coalesce('(' || character_maximum_length || ')', '')
    || ' null=' || is_nullable || ' def=' || coalesce(column_default, '')
from information_schema.columns
where table_schema = 'public' and table_name in ('users', 'tasks')
order by 1;

select indexdef
from pg_indexes
where schemaname = 'public' and tablename in ('users', 'tasks')
order by 1;
